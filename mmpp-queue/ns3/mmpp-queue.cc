#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/point-to-point-module.h"

#include <algorithm>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <unordered_map>

using namespace ns3;

namespace
{
constexpr double SERVICE_RATE = 1250.0;
constexpr double WIRE_MEAN = 1000.0;
constexpr uint16_t IPV4_PROTOCOL = 0x0800;
constexpr uint32_t PPP_BYTES = 2;

class Measurements
{
  public:
    void OpenTrace(const std::string& path, Time duration)
    {
        if (!path.empty())
        {
            m_trace.open(path);
            NS_ABORT_MSG_IF(!m_trace, "Cannot open queue trace: " << path);
            m_trace << "time_s,nq\n" << std::setprecision(15);
            m_traceDuration = duration;
        }
    }

    void Begin()
    {
        m_active = true;
        m_start = m_lastChange = Simulator::Now();
        Trace(Seconds(0), m_nq);
    }

    void End()
    {
        const Time now = Simulator::Now();
        Accumulate(now);
        m_duration = (now - m_start).GetSeconds();
        Trace(std::min(now - m_start, m_traceDuration), m_traceNq);
        m_active = false;
    }

    void RecordSend(Ptr<Packet> packet, uint32_t bytes, Ptr<NetDevice> device)
    {
        const auto uid = packet->GetUid();
        m_inFlight.emplace(uid, InFlight{Simulator::Now(), bytes, m_active});
        if (m_active)
        {
            ++m_sent;
        }
        if (!device->Send(packet, device->GetBroadcast(), IPV4_PROTOCOL))
        {
            m_inFlight.erase(uid);
            if (m_active)
            {
                ++m_dropped;
            }
        }
    }

    void Receive(Ptr<const Packet> packet)
    {
        const auto found = m_inFlight.find(packet->GetUid());
        NS_ABORT_MSG_IF(found == m_inFlight.end(), "Received an unknown packet");
        const auto& sent = found->second;
        // Goodput is defined by the receive timestamp within the window.
        if (m_active)
        {
            m_payloadBytes += sent.bytes;
        }
        // Delay follows the measured arrival cohort through the final drain.
        if (sent.measured)
        {
            ++m_received;
            m_delaySum += (Simulator::Now() - sent.time).GetSeconds();
        }
        m_inFlight.erase(found);
    }

    void QueueChanged(uint32_t, uint32_t current)
    {
        if (m_active)
        {
            const Time now = Simulator::Now();
            Accumulate(now);
            Trace(now - m_start, current);
        }
        m_nq = current;
    }

    void Write(double rho, double b, double tau, uint32_t capacity, uint64_t run, bool header)
    {
        NS_ABORT_MSG_IF(!m_inFlight.empty() || m_sent != m_dropped + m_received,
                        "Packet counters do not balance after the drain");
        if (m_trace.is_open())
        {
            m_trace.close();
            NS_ABORT_MSG_IF(!m_trace, "Cannot write queue trace");
        }
        if (header)
        {
            std::cout << "rho,b,tau,K,run,sent,dropped,received,loss,mean_delay_s,mean_nq,"
                         "goodput_mbps\n";
        }
        const double delay = m_received ? m_delaySum / m_received : 0.0;
        const double meanNq = m_duration > 0 ? m_area / m_duration : 0.0;
        const double goodput = m_duration > 0 ? m_payloadBytes * 8.0 / (1e6 * m_duration) : 0.0;
        std::cout << std::setprecision(15) << rho << ',' << b << ',' << tau << ',' << capacity
                  << ',' << run << ',' << m_sent << ',' << m_dropped << ',' << m_received
                  << ',' << static_cast<double>(m_dropped) / m_sent << ',' << delay << ','
                  << meanNq << ',' << goodput << '\n';
    }

  private:
    struct InFlight
    {
        Time time;
        uint32_t bytes;
        bool measured;
    };

    void Accumulate(Time now)
    {
        m_area += m_nq * (now - m_lastChange).GetSeconds();
        m_lastChange = now;
    }

    void Trace(Time elapsed, uint32_t nq)
    {
        if (m_trace.is_open() && elapsed <= m_traceDuration)
        {
            m_traceNq = nq;
            m_trace << elapsed.GetSeconds() << ',' << nq << '\n';
        }
    }

    bool m_active{false};
    Time m_start;
    Time m_lastChange;
    Time m_traceDuration;
    uint32_t m_nq{0};
    uint32_t m_traceNq{0};
    uint64_t m_sent{0};
    uint64_t m_dropped{0};
    uint64_t m_received{0};
    uint64_t m_payloadBytes{0};
    double m_delaySum{0};
    double m_area{0};
    double m_duration{0};
    std::ofstream m_trace;
    std::unordered_map<uint64_t, InFlight> m_inFlight;
};
} // namespace

namespace ns3
{
class MmppSource : public Application
{
  public:
    static TypeId GetTypeId();

    void Setup(Ptr<NetDevice> device, Measurements& measurements)
    {
        m_device = device;
        m_measurements = &measurements;
        m_initialPhase->SetStream(0);
        m_phaseTime->SetStream(1);
        m_interarrival->SetStream(2);
        m_wireSize->SetStream(3);
    }

  private:
    void StartApplication() override
    {
        m_phase = m_initialPhase->GetInteger(0, 1);
        if (m_nPackets / 10 == 0)
        {
            m_measurements->Begin();
        }
        SchedulePhaseChange();
        SchedulePacket();
    }

    void StopApplication() override
    {
        Simulator::Cancel(m_phaseEvent);
        Simulator::Cancel(m_packetEvent);
    }

    void SchedulePhaseChange()
    {
        const double mean = 1.0 / m_switchRate;
        m_phaseEvent = Simulator::Schedule(Seconds(m_phaseTime->GetValue(mean, 0)),
                                           &MmppSource::ChangePhase,
                                           this);
    }

    void SchedulePacket()
    {
        const double rate = m_phase == 0 ? m_lambda0 : m_lambda1;
        if (rate > 0)
        {
            m_packetEvent = Simulator::Schedule(Seconds(m_interarrival->GetValue(1.0 / rate, 0)),
                                                 &MmppSource::SendPacket,
                                                 this);
        }
    }

    void ChangePhase()
    {
        // Exponential arrivals can be resampled at the CTMC phase boundary.
        Simulator::Cancel(m_packetEvent);
        m_phase = 1 - m_phase;
        SchedulePhaseChange();
        SchedulePacket();
    }

    void SendPacket()
    {
        const auto bytes = std::round(m_wireSize->GetValue(m_wireMean, 0));
        const auto payload = static_cast<uint32_t>(
            std::clamp(bytes - PPP_BYTES, 0.0, static_cast<double>(m_device->GetMtu())));
        m_measurements->RecordSend(Create<Packet>(payload), payload, m_device);

        ++m_generated;
        if (m_generated == m_nPackets / 10)
        {
            m_measurements->Begin();
        }
        if (m_generated == m_nPackets)
        {
            m_measurements->End();
            Simulator::Cancel(m_phaseEvent);
            return;
        }
        SchedulePacket();
    }

    double m_lambda0{1000.0};
    double m_lambda1{1000.0};
    double m_switchRate{12.5};
    double m_wireMean{WIRE_MEAN};
    uint64_t m_nPackets{1000000};
    uint64_t m_generated{0};
    uint32_t m_phase{0};
    Ptr<NetDevice> m_device;
    Measurements* m_measurements{nullptr};
    Ptr<UniformRandomVariable> m_initialPhase{CreateObject<UniformRandomVariable>()};
    Ptr<ExponentialRandomVariable> m_phaseTime{CreateObject<ExponentialRandomVariable>()};
    Ptr<ExponentialRandomVariable> m_interarrival{CreateObject<ExponentialRandomVariable>()};
    Ptr<ExponentialRandomVariable> m_wireSize{CreateObject<ExponentialRandomVariable>()};
    EventId m_phaseEvent;
    EventId m_packetEvent;
};

NS_OBJECT_ENSURE_REGISTERED(MmppSource);

TypeId
MmppSource::GetTypeId()
{
    static TypeId tid =
        TypeId("ns3::MmppSource")
            .SetParent<Application>()
            .SetGroupName("Applications")
            .AddConstructor<MmppSource>()
            .AddAttribute("Lambda0", "Arrival rate in the low phase (packets/s).",
                          DoubleValue(1000), MakeDoubleAccessor(&MmppSource::m_lambda0),
                          MakeDoubleChecker<double>(0))
            .AddAttribute("Lambda1", "Arrival rate in the high phase (packets/s).",
                          DoubleValue(1000), MakeDoubleAccessor(&MmppSource::m_lambda1),
                          MakeDoubleChecker<double>(0))
            .AddAttribute("SwitchRate", "Rate of leaving either phase (1/s).",
                          DoubleValue(12.5), MakeDoubleAccessor(&MmppSource::m_switchRate),
                          MakeDoubleChecker<double>(std::numeric_limits<double>::min()))
            .AddAttribute("WireMean", "Mean exponential sample before rounding (bytes).",
                          DoubleValue(WIRE_MEAN), MakeDoubleAccessor(&MmppSource::m_wireMean),
                          MakeDoubleChecker<double>(std::numeric_limits<double>::min()))
            .AddAttribute("NPackets", "Total attempted packet arrivals.",
                          UintegerValue(1000000), MakeUintegerAccessor(&MmppSource::m_nPackets),
                          MakeUintegerChecker<uint64_t>(2));
    return tid;
}
} // namespace ns3

int
main(int argc, char* argv[])
{
    double rho = 0.8;
    double b = 1.0;
    double tau = 100.0;
    int64_t capacity = 20;
    uint64_t run = 0;
    uint64_t nPackets = 1000000;
    double traceSeconds = 2.0;
    std::string trace;
    bool header = false;

    CommandLine cmd(__FILE__);
    cmd.AddValue("rho", "Mean offered load", rho);
    cmd.AddValue("b", "High-state arrival rate divided by mean rate (1 to 2)", b);
    cmd.AddValue("tau", "Mean phase duration in mean service times", tau);
    cmd.AddValue("K", "System capacity including the packet in service", capacity);
    cmd.AddValue("run", "RNG run (substream number)", run);
    cmd.AddValue("nPackets", "Number of attempted arrivals", nPackets);
    cmd.AddValue("traceSeconds", "Duration of queue trace after warm-up", traceSeconds);
    cmd.AddValue("trace", "Queue trace CSV file path", trace);
    cmd.AddValue("header", "Print CSV column names", header);
    cmd.Parse(argc, argv);

    if (capacity < 2)
    {
        std::cerr << "K must be >= 2 (including the packet in service)\n";
        return 1;
    }
    if (capacity > std::numeric_limits<uint32_t>::max())
    {
        std::cerr << "K exceeds the queue capacity limit\n";
        return 1;
    }
    if (!std::isfinite(rho) || rho <= 0 || !(b >= 1 && b <= 2) || !std::isfinite(tau) ||
        tau <= 0 || nPackets < 2 || !std::isfinite(traceSeconds) || traceSeconds < 0)
    {
        std::cerr << "Require rho > 0, 1 <= b <= 2, tau > 0, nPackets >= 2 and traceSeconds >= 0\n";
        return 1;
    }

    RngSeedManager::SetSeed(1);
    RngSeedManager::SetRun(run);
    NodeContainer nodes;
    nodes.Create(2);
    PointToPointHelper link;
    link.SetDeviceAttribute("DataRate", StringValue("10Mbps"));
    link.SetDeviceAttribute("Mtu", UintegerValue(65535));
    link.SetChannelAttribute("Delay", TimeValue(Seconds(0)));
    link.SetQueue("ns3::DropTailQueue<Packet>", "MaxSize",
                  QueueSizeValue(QueueSize(QueueSizeUnit::PACKETS, capacity - 1)));
    NetDeviceContainer devices = link.Install(nodes);

    Measurements measurements;
    measurements.OpenTrace(trace, Seconds(traceSeconds));
    auto sender = DynamicCast<PointToPointNetDevice>(devices.Get(0));
    const bool queueConnected = sender->GetQueue()->TraceConnectWithoutContext(
        "PacketsInQueue", MakeCallback(&Measurements::QueueChanged, &measurements));
    const bool rxConnected = devices.Get(1)->TraceConnectWithoutContext(
        "MacRx", MakeCallback(&Measurements::Receive, &measurements));
    NS_ABORT_MSG_IF(!queueConnected || !rxConnected, "Could not connect ns-3 trace sources");

    auto source = CreateObject<MmppSource>();
    source->SetAttribute("Lambda0", DoubleValue((2 - b) * rho * SERVICE_RATE));
    source->SetAttribute("Lambda1", DoubleValue(b * rho * SERVICE_RATE));
    source->SetAttribute("SwitchRate", DoubleValue(SERVICE_RATE / tau));
    source->SetAttribute("WireMean", DoubleValue(WIRE_MEAN));
    source->SetAttribute("NPackets", UintegerValue(nPackets));
    source->Setup(sender, measurements);
    nodes.Get(0)->AddApplication(source);
    source->SetStartTime(Seconds(0));

    Simulator::Run();
    measurements.Write(rho, b, tau, capacity, run, header);
    Simulator::Destroy();
}
