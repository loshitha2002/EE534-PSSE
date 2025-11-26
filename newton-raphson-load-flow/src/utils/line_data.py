class LineData:
    def __init__(self, line_id, from_bus, to_bus, resistance, reactance, capacity):
        self.line_id = line_id
        self.from_bus = from_bus
        self.to_bus = to_bus
        self.resistance = resistance
        self.reactance = reactance
        self.capacity = capacity

    def __repr__(self):
        return f"LineData(line_id={self.line_id}, from_bus={self.from_bus}, to_bus={self.to_bus}, resistance={self.resistance}, reactance={self.reactance}, capacity={self.capacity})"

def load_line_data(file_path):
    import json
    with open(file_path, 'r') as file:
        line_data_list = json.load(file)
    
    lines = []
    for line in line_data_list:
        line_obj = LineData(
            line_id=line['line_id'],
            from_bus=line['from_bus'],
            to_bus=line['to_bus'],
            resistance=line['resistance'],
            reactance=line['reactance'],
            capacity=line['capacity']
        )
        lines.append(line_obj)
    
    return lines