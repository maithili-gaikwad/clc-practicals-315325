import math


class WebInstance:
    def __init__(self, instance_id, capacity_rps=100):
        self.instance_id = instance_id
        self.capacity_rps = capacity_rps
        self.handled_requests = 0


class CloudAutoScaler:
    def __init__(self, min_instances=1, max_instances=6, capacity_per_instance=100):
        self.min_instances = min_instances
        self.max_instances = max_instances
        self.capacity_per_instance = capacity_per_instance
        self.counter = 0
        self.instances = []
        self.scale_to(min_instances)

    def scale_to(self, target):
        clamped = max(self.min_instances, min(self.max_instances, target))
        action = "UNCHANGED"
        while len(self.instances) < clamped:
            self.counter += 1
            self.instances.append(WebInstance(f"web-replica-{self.counter}", self.capacity_per_instance))
            action = "SCALE_OUT"
        while len(self.instances) > clamped:
            self.instances.pop()
            action = "SCALE_IN"
        return action

    def process_traffic(self, incoming_rps):
        needed = math.ceil(incoming_rps / (self.capacity_per_instance * 0.75))
        action = self.scale_to(needed)
        per_node = incoming_rps / len(self.instances)
        cpu_pct = round((per_node / self.capacity_per_instance) * 100.0, 1)
        for inst in self.instances:
            inst.handled_requests += int(per_node)
        return {
            "incoming_rps": incoming_rps,
            "active_instances": len(self.instances),
            "action": action,
            "avg_cpu_pct": cpu_pct,
            "replica_ids": [i.instance_id for i in self.instances]
        }


def main():
    scaler = CloudAutoScaler(min_instances=1, max_instances=6, capacity_per_instance=100)
    traffic_profile = [45, 95, 210, 340, 260, 130, 50]
    for step, rps in enumerate(traffic_profile, start=1):
        report = scaler.process_traffic(rps)
        print(
            f"Window {step} | RPS: {report['incoming_rps']:3d} | "
            f"Action: {report['action']:<9} | Replicas: {report['active_instances']} | "
            f"Avg CPU: {report['avg_cpu_pct']:5.1f}%"
        )


if __name__ == "__main__":
    main()
