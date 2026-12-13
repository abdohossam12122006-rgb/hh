

from problem1_arrivals import make_customers
from problem1_bank import Bank


class BankStatistics:
    """Computes performance metrics for the multi-channel bank simulation."""

    def __init__(self, records, drive_in_tellers=1, inside_tellers=1, service_employees=1):
        self.records = records
        self.stations = ["Drive-in teller", "Inside teller", "Customer service"]
        self.server_counts = {
            "Drive-in teller": drive_in_tellers,
            "Inside teller": inside_tellers,
            "Customer service": service_employees,
        }
        # Total simulation duration ends when the last customer departs
        self.total_sim_time = max((r.end for r in records), default=0)

    def calculate_waiting_metrics(self):
        """Calculates average waiting time per queue and overall average wait time."""
        if not self.records:
            return {s: 0.0 for s in self.stations}, 0.0

        wait_times = {s: [] for s in self.stations}
        for record in self.records:
            wait_times[record.station].append(record.wait)

        # Compute mean waiting time for each individual queue
        avg_wait_per_queue = {
            s: (sum(wait_times[s]) / len(wait_times[s]) if wait_times[s] else 0.0)
            for s in self.stations
        }
        # Compute overall average waiting time across all customers
        overall_avg_wait = sum(r.wait for r in self.records) / len(self.records)

        return avg_wait_per_queue, overall_avg_wait

    def calculate_max_queue_lengths(self):
        """Finds the maximum queue length observed in each of the three queues."""
        max_lengths = {s: 0 for s in self.stations}
        for record in self.records:
            if record.queue_length > max_lengths[record.station]:
                max_lengths[record.station] = record.queue_length
        return max_lengths

    def calculate_idle_portions(self):
        """Computes the portion of idle time for each server type."""
        if self.total_sim_time == 0:
            return {s: 0.0 for s in self.stations}

        # Sum total busy time per station from all service records
        busy_times = {s: 0 for s in self.stations}
        for record in self.records:
            busy_times[record.station] += record.service_time

        idle_portions = {}
        for station in self.stations:
            total_available_time = self.total_sim_time * self.server_counts[station]
            if total_available_time > 0:
                idle_time = total_available_time - busy_times[station]
                idle_portions[station] = idle_time / total_available_time
            else:
                idle_portions[station] = 0.0

        return idle_portions

    def get_summary(self):
        """Returns a complete dictionary of all computed bank statistics."""
        avg_wait_per_queue, overall_avg_wait = self.calculate_waiting_metrics()
        return {
            "total_simulation_time": self.total_sim_time,
            "avg_wait_per_queue": avg_wait_per_queue,
            "overall_avg_wait": overall_avg_wait,
            "max_queue_lengths": self.calculate_max_queue_lengths(),
            "idle_portions": self.calculate_idle_portions(),
        }


if __name__ == "__main__":
    # Run a test simulation for 10 customers
    customers = make_customers(10)
    bank = Bank()
    records = bank.run(customers)

    stats = BankStatistics(records)
    summary = stats.get_summary()

    print("=== Bank Performance Metrics ===")
    print(f"Total Simulation Time: {summary['total_simulation_time']} mins")
    print("Average Waiting Time per Queue:", {k: round(v, 2) for k, v in summary["avg_wait_per_queue"].items()})
    print(f"Overall Average Waiting Time: {round(summary['overall_avg_wait'], 2)} mins")
    print("Max Queue Length per Queue:", summary["max_queue_lengths"])
    print("Idle Time Portion per Server:", {k: f"{round(v * 100, 2)}%" for k, v in summary["idle_portions"].items()})