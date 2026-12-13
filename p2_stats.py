

from problem2_inventory import InventoryDealer

# Financial constants defined in the problem statement (in LE)
PROFIT_PER_CAR = 10000
HOLDING_COST_PER_CAR = 1000
ORDER_COST = 20000


class DealerStatistics:
    """Computes inventory, shortage, and profit metrics for the car dealer simulation."""

    def __init__(self, day_records):
        self.day_records = day_records
        self.days_count = len(day_records)

    def calculate_average_ending_units(self):
        """Calculates the average ending units in both the showroom and inventory."""
        if self.days_count == 0:
            return 0.0, 0.0

        total_showroom = sum(r.ending_showroom for r in self.day_records)
        total_inventory = sum(r.ending_inventory for r in self.day_records)

        return total_showroom / self.days_count, total_inventory / self.days_count

    def calculate_shortage_days(self):
        """Counts the number of days where demand exceeded available cars."""
        return sum(1 for r in self.day_records if r.shortage > 0)

    def calculate_profit_metrics(self):
        """Computes daily net profits, total net profit, and average daily net profit."""
        if self.days_count == 0:
            return [], 0, 0.0

        daily_profits = []
        for record in self.day_records:
            revenue = record.sold * PROFIT_PER_CAR
            holding_cost = (record.ending_inventory + record.ending_showroom) * HOLDING_COST_PER_CAR
            # Order cost is incurred only on days when an order is placed
            order_cost = ORDER_COST if record.order is not None else 0

            net_profit = revenue - holding_cost - order_cost
            daily_profits.append(net_profit)

        total_net_profit = sum(daily_profits)
        avg_net_profit = total_net_profit / self.days_count

        return daily_profits, total_net_profit, avg_net_profit

    def get_summary(self):
        """Returns a complete dictionary of all computed car dealer statistics."""
        avg_showroom, avg_inventory = self.calculate_average_ending_units()
        daily_profits, total_profit, avg_profit = self.calculate_profit_metrics()

        return {
            "avg_ending_showroom": avg_showroom,
            "avg_ending_inventory": avg_inventory,
            "shortage_days": self.calculate_shortage_days(),
            "daily_profits": daily_profits,
            "total_net_profit": total_profit,
            "avg_net_profit": avg_profit,
        }


if __name__ == "__main__":
    # Run a test simulation for 10 days with default review period N = 3
    dealer = InventoryDealer(inventory=3, showroom=4, review_period=3)
    records = dealer.run(10)

    stats = DealerStatistics(records)
    summary = stats.get_summary()

    print("=== Car Dealer Performance Metrics ===")
    print(f"Average Ending Showroom Units: {round(summary['avg_ending_showroom'], 2)}")
    print(f"Average Ending Inventory Units: {round(summary['avg_ending_inventory'], 2)}")
    print(f"Number of Shortage Days: {summary['shortage_days']}")
    print(f"Total Net Profit (10 days): {summary['total_net_profit']} LE")
    print(f"Average Daily Net Profit: {round(summary['avg_net_profit'], 2)} LE")