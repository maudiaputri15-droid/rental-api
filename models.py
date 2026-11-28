class Vehicle:
    """Class induk untuk semua kendaraan."""

    kind = "kendaraan"

    def __init__(self, vehicle_id, name, plate, daily_rate):
        self.vehicle_id = vehicle_id
        self.name = name
        self.plate = plate
        self.daily_rate = daily_rate
        self._renter = None  # encapsulation: hanya diubah lewat method
        self._days = 0

    @property
    def is_available(self):
        return self._renter is None

    def total_cost(self, days):
        return self.daily_rate * days

    def rent(self, renter, days):
        if not self.is_available:
            raise ValueError("Kendaraan sedang disewa")
        self._renter = renter
        self._days = days

    def give_back(self):
        if self.is_available:
            raise ValueError("Kendaraan tidak sedang disewa")
        cost = self.total_cost(self._days)
        self._renter = None
        self._days = 0
        return cost

    def to_dict(self):
        return {
            "id": self.vehicle_id,
            "type": self.kind,
            "name": self.name,
            "plate": self.plate,
            "daily_rate": self.daily_rate,
            "available": self.is_available,
            "renter": self._renter,
        }


class Motorcycle(Vehicle):  # inheritance
    kind = "motor"


class Car(Vehicle):  # inheritance
    kind = "mobil"
    DISCOUNT_DAYS = 7

    def total_cost(self, days):  # polymorphism: aturan biaya mobil berbeda
        cost = super().total_cost(days)
        if days >= self.DISCOUNT_DAYS:
            cost = cost * 90 // 100  # diskon 10%
        return cost


class Rental:
    """Mengelola data sementara dengan dictionary {id: Vehicle}."""

    TYPES = {"motor": Motorcycle, "mobil": Car}

    def __init__(self):
        self._vehicles = {}
        self._next_id = 1

    def add(self, kind, name, plate, daily_rate):
        for vehicle in self._vehicles.values():
            if vehicle.plate.upper() == plate.upper():
                raise ValueError("Nomor plat sudah terdaftar")
        vehicle = self.TYPES[kind](self._next_id, name, plate, daily_rate)
        self._vehicles[vehicle.vehicle_id] = vehicle
        self._next_id += 1
        return vehicle

    def all(self, only_available=False):
        result = []  # list
        for vehicle in self._vehicles.values():
            if only_available and not vehicle.is_available:
                continue
            result.append(vehicle)
        return result

    def get(self, vehicle_id):
        if vehicle_id not in self._vehicles:
            raise KeyError("Kendaraan tidak ditemukan")
        return self._vehicles[vehicle_id]

    def delete(self, vehicle_id):
        vehicle = self.get(vehicle_id)
        if not vehicle.is_available:
            raise ValueError("Kendaraan yang sedang disewa tidak bisa dihapus")
        del self._vehicles[vehicle_id]
