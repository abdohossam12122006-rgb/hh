import random
from problem1_arrivals import pick, make_customers

# service time tables (minutes) with cumulative probabilities
TELLER_TIMES = [2, 3, 4]
TELLER_CDF = [0.20, 0.50, 1.00]
DESK_TIMES = [4, 6, 8]
DESK_CDF = [0.20, 0.70, 1.00]


class Station:
    # one queue with one or more servers (queue_size = None means unlimited)
    def __init__(self, name, servers, times, cdf, queue_size=None):
        self.name = name
        self.servers = servers
        self.times = times
        self.cdf = cdf
        self.queue_size = queue_size
        self.free_at = [0] * servers    # time each server becomes free
        self.end_times = []             # end times of customers still inside

    def customers_inside(self, time):
        self.end_times = [e for e in self.end_times if e > time]
        return len(self.end_times)

    def is_full(self, time):
        if self.queue_size is None:
            return False
        return self.customers_inside(time) >= self.servers + self.queue_size

    def accept(self, time, service_time):
        inside = self.customers_inside(time)
        server = self.free_at.index(min(self.free_at))
        start = max(time, self.free_at[server])
        end = start + service_time
        self.free_at[server] = end
        self.end_times.append(end)
        queue_length = max(0, inside + 1 - self.servers)
        return server, start, end, queue_length


class ServiceRecord:
    def __init__(self, customer, station, server, r3, service_time, start, end, queue_length):
        self.customer = customer
        self.station = station
        self.server = server
        self.r3 = r3
        self.service_time = service_time
        self.start = start
        self.end = end
        self.wait = start - customer.arrival
        self.queue_length = queue_length


class Bank:
    def __init__(self, drive_in_tellers=1, inside_tellers=1, service_employees=1):
        self.drive_in = Station("Drive-in teller", drive_in_tellers, TELLER_TIMES, TELLER_CDF, 2)
        self.inside_teller = Station("Inside teller", inside_tellers, TELLER_TIMES, TELLER_CDF)
        self.service_desk = Station("Customer service", service_employees, DESK_TIMES, DESK_CDF)
        self.records = []

    def choose_station(self, customer):
        if customer.service == "account":
            return self.service_desk
        if not self.drive_in.is_full(customer.arrival):
            return self.drive_in
        return self.inside_teller       # drive-in queue is full

    def serve(self, customer):
        station = self.choose_station(customer)
        r3 = random.random()
        service_time = pick(station.times, station.cdf, r3)
        server, start, end, queue_length = station.accept(customer.arrival, service_time)
        self.records.append(ServiceRecord(customer, station.name, server, r3,
                                          service_time, start, end, queue_length))

    def run(self, customers):
        for customer in customers:
            self.serve(customer)
        return self.records


if __name__ == "__main__":
    bank = Bank()
    print("No  Arr  Type     Station            r3    Serv  Start  End  Wait  Queue")
    for r in bank.run(make_customers(10)):
        c = r.customer
        print(c.number, c.arrival, c.service, r.station, round(r.r3, 2),
              r.service_time, r.start, r.end, r.wait, r.queue_length)
