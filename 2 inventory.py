import random
from problem2_demand import pick, demands, demand_cdf, CarDealer

# lead time table
LEAD_TIMES = [1, 2, 3]
LEAD_CDF = [0.40, 0.75, 1.00]

SHOWROOM_MAX = 5
INVENTORY_MAX = 10


class Order:
    def __init__(self, quantity, lead_time, placed_day, r_lead=None):
        self.quantity = quantity
        self.lead_time = lead_time
        self.placed_day = placed_day
        # placed at close of business, arrives at the start of day placed + lead + 1
        self.arrival_day = placed_day + lead_time + 1
        self.r_lead = r_lead


class DayRecord:
    def __init__(self, day, received, r_demand, demand, sold, shortage, inventory, showroom, order):
        self.day = day
        self.received = received
        self.r_demand = r_demand
        self.demand = demand
        self.sold = sold
        self.shortage = shortage
        self.ending_inventory = inventory
        self.ending_showroom = showroom
        self.order = order


class InventoryDealer(CarDealer):
    def __init__(self, inventory=3, showroom=4, review_period=3):
        super().__init__(inventory, showroom)
        self.review_period = review_period
        self.pending = [Order(5, 2, 0)]     # first order: 5 cars after 2 days (day 3)
        self.orders = []                    # every order placed by the dealer

    def receive_orders(self, day):
        received = 0
        for order in list(self.pending):
            if order.arrival_day == day:
                self.pending.remove(order)
                # showroom is filled first, then the inventory
                to_showroom = min(order.quantity, SHOWROOM_MAX - self.showroom)
                to_inventory = order.quantity - to_showroom
                self.showroom += to_showroom
                self.inventory += to_inventory
                received += order.quantity
        return received

    def place_order(self, day):
        on_the_way = sum(o.quantity for o in self.pending)
        quantity = SHOWROOM_MAX + INVENTORY_MAX - self.inventory - self.showroom - on_the_way
        if quantity <= 0:
            return None
        r_lead = random.random()
        order = Order(quantity, pick(LEAD_TIMES, LEAD_CDF, r_lead), day, r_lead)
        self.pending.append(order)
        self.orders.append(order)
        return order

    def simulate_day(self, day):
        received = self.receive_orders(day)
        r = random.random()
        demand = pick(demands, demand_cdf, r)
        sold, shortage = self.sell(demand)
        order = None
        if day % self.review_period == 0:
            order = self.place_order(day)
        return DayRecord(day, received, r, demand, sold, shortage,
                         self.inventory, self.showroom, order)

    def run(self, days):
        return [self.simulate_day(day) for day in range(1, days + 1)]


if __name__ == "__main__":
    dealer = InventoryDealer()
    print("Day  Recv  r_dem  Dem  Sold  Short  EndInv  EndShow  Order")
    for r in dealer.run(10):
        o = r.order
        print(r.day, r.received, round(r.r_demand, 2), r.demand, r.sold, r.shortage,
              r.ending_inventory, r.ending_showroom,
              "-" if o is None else (o.quantity, round(o.r_lead, 2), o.lead_time, o.arrival_day))
