import csv
import math
import random


def positive_number(prompt, number_type):
    while True:
        raw = input(prompt)
        try:
            value = number_type(raw)
        except ValueError:
            pass
        else:
            if value > 0 and (number_type is int or math.isfinite(value)):
                return value
        if number_type is int:
            print("Invalid input. Try again with a whole number greater than 0.")
        else:
            print("Invalid input. Try again with a positive finite number, e.g. 0.1.")


def choose(prompt, options):
    while True:
        value = input(prompt).strip().lower()
        if value in options:
            return value
        print(f"Invalid input. Try again: enter {' or '.join(options)}.")


def Parameters():
    print("NETWORK PARAMETERS")
    inputs = positive_number("Number of inputs: ", int)
    hidden = positive_number("Number of hidden units: ", int)
    outputs = positive_number("Number of output units: ", int)
    epochs = positive_number("Number of epochs: ", int)
    activation = choose("Activation (sigmoid/step): ", ("sigmoid", "step"))
    rate = positive_number("Learning rate: ", float)
    return inputs, hidden, outputs, epochs, activation, rate


def parse_sample(row, inputs, outputs):
    if len(row) != inputs + outputs:
        raise ValueError(f"Enter {inputs} input(s) followed by {outputs} target(s), separated by commas.")
    try:
        values = [float(cell) for cell in row]
    except ValueError:
        raise ValueError("Enter a number in each column.") from None
    if not all(math.isfinite(value) for value in values):
        raise ValueError("All values must be finite numbers.")
    # An XOR row like 1,0,1 has two inputs and a target of 1.
    return values[:inputs], values[inputs:]


def Input(inputs, outputs):
    mode = choose("Training data (manual/csv): ", ("manual", "csv"))
    if mode == "manual":
        count = positive_number("Number of training samples: ", int)
        print("Enter inputs followed by targets, separated by commas.")
        samples = []
        while len(samples) < count:
            row = input(f"Sample {len(samples) + 1}: ").split(",")
            try:
                samples.append(parse_sample(row, inputs, outputs))
            except ValueError as error:
                print(f"Invalid input. {error} Try this sample again.")
        return samples

    while True:
        path = input("CSV file path (no header): ").strip().strip('"')
        try:
            samples = []
            with open(path, newline="", encoding="utf-8-sig") as file:
                reader = csv.reader(file, strict=True)
                for row in reader:
                    if row:
                        try:
                            samples.append(parse_sample(row, inputs, outputs))
                        except ValueError as error:
                            raise ValueError(f"Row {reader.line_num}: {error}") from None
            if not samples:
                raise ValueError("The file contains no training samples.")
            return samples
        except (OSError, ValueError, csv.Error) as error:
            print(f"Could not load the CSV. {error} Check the file and try again.")


def Structure(inputs, hidden, outputs):
    # Each row stores the weights going into one neuron.
    input_to_hidden = [[0.0] * inputs for _ in range(hidden)]
    hidden_to_output = [[0.0] * hidden for _ in range(outputs)]
    return input_to_hidden, hidden_to_output


def Initialise(network, rng):
    for layer in network:
        for neuron in layer:
            for i in range(len(neuron)):
                neuron[i] = rng.random()


def Introduced(samples, rng):
    # Shuffle a copy so the final table stays in the original order.
    order = list(samples)
    rng.shuffle(order)
    yield from order


def Output(inputs, network, activation):
    layer_inputs = inputs
    layer_outputs = []
    for layer in network:
        result = []
        for neuron in layer:
            total = sum(w * x for w, x in zip(neuron, layer_inputs))
            if activation == "step":
                value = float(total >= 0.5)
            elif total >= 0:
                value = 1 / (1 + math.exp(-total))
            else:
                exp_total = math.exp(total)
                value = exp_total / (1 + exp_total)
            result.append(value)
        layer_outputs.append(result)
        layer_inputs = result
    return layer_outputs


def WeightUpdate(network, inputs, hidden, predicted, targets, rate):
    input_to_hidden, hidden_to_output = network
    errors = [t - y for t, y in zip(targets, predicted)]
    for j, neuron in enumerate(hidden_to_output):
        for i, x in enumerate(hidden):
            neuron[i] += rate * errors[j] * x


    # XOR has one output, so this is just target minus prediction.
    hidden_error = sum(errors) / len(errors)
    for neuron in input_to_hidden:
        for i, x in enumerate(inputs):
            neuron[i] += rate * hidden_error * x


def Print(network, heading):
    print("\n" + heading)
    for layer, source, destination in zip(network, ("I", "H"), ("H", "O")):
        for j, neuron in enumerate(layer, start=1):
            for i, weight in enumerate(neuron, start=1):
                print(f"  {source}{i} -> {destination}{j}   {weight: .6f}")


def mean_squared_error(samples, network, activation):
    total = 0.0
    for inputs, targets in samples:
        _, predicted = Output(inputs, network, activation)
        total += sum((t - y) ** 2 for t, y in zip(targets, predicted))
    return total / (len(samples) * len(samples[0][1]))


def main():
    inputs, hidden, outputs, epochs, activation, rate = Parameters()
    samples = Input(inputs, outputs)
    # Use the same seed to repeat the run in the report.
    rng = random.Random(42)
    network = Structure(inputs, hidden, outputs)
    Initialise(network, rng)

    print(f"\nNETWORK STRUCTURE: {inputs} inputs -> {hidden} hidden -> {outputs} output(s)")
    Print(network, "INITIAL RANDOM WEIGHTS")

    print("\nTRAINING PROGRESS - mean squared error on the training samples")
    print(f"Epoch {0:3d}   MSE {mean_squared_error(samples, network, activation):.6f}")
    for epoch in range(1, epochs + 1):
        for x, targets in Introduced(samples, rng):
            h, y = Output(x, network, activation)
            WeightUpdate(network, x, h, y, targets, rate)
        print(f"Epoch {epoch:3d}   MSE {mean_squared_error(samples, network, activation):.6f}")

    Print(network, "FINAL TRAINED WEIGHTS")
    print("\nFINAL PREDICTIONS (binary threshold = 0.5)")
    correct = 0
    for x, targets in samples:
        _, y = Output(x, network, activation)
        classes = [int(value >= 0.5) for value in y]
        if classes == targets:
            correct += 1
        print(f"Input {x} | target {targets} | output {[round(v, 4) for v in y]} | class {classes}")
    print(f"Correct training patterns: {correct}/{len(samples)}")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nInput cancelled.")
