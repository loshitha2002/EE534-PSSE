class Bus:
    def __init__(self, bus_id, bus_type, voltage_magnitude, voltage_angle, load_real, load_reactive, generation_real, generation_reactive):
        self.bus_id = bus_id
        self.bus_type = bus_type
        self.voltage_magnitude = voltage_magnitude
        self.voltage_angle = voltage_angle
        self.load_real = load_real
        self.load_reactive = load_reactive
        self.generation_real = generation_real
        self.generation_reactive = generation_reactive

def load_bus_data(bus_data):
    buses = []
    for data in bus_data:
        bus = Bus(
            bus_id=data['bus_id'],
            bus_type=data['bus_type'],
            voltage_magnitude=data['voltage_magnitude'],
            voltage_angle=data['voltage_angle'],
            load_real=data['load_real'],
            load_reactive=data['load_reactive'],
            generation_real=data['generation_real'],
            generation_reactive=data['generation_reactive']
        )
        buses.append(bus)
    return buses