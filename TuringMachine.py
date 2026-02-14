class TuringMachine(object):
    def __init__(self, k, states, transitions, start, halt):
        self.k = k
        self.tapes = []
        self.states = states
        self.transitions = transitions
        self.blank = 'b'
        self.current_state = start
        self.halt = halt
        for tape in range(k):
            if(tape == 0):
                self.tapes.append(Tape(self.blank, mode="ro"))
            else:
                self.tapes.append(Tape(self.blank))
    
    def step(self):
        print("----Before Transition----")
        print(f"Current State: {self.current_state}")
        symbols = tuple(t.read() for t in self.tapes)
        print(f"Symbols read: {symbols}")
        for i, tape in enumerate(self.tapes):
            print(f"Tape {i}:")
            print(tape.visualize())

        key = (self.current_state, symbols)
        if key not in self.transitions:
            self.current_state = self.halt
            print("No transitions found! Halting.")
            return
        new_state, write, move = self.transitions[key]
        print("----After Transition----")
        print(f"Next State: {new_state}")
        print(f"Write back to {self.k} tapes: {write}")
        print(f"Move {self.k} tape heads as: {move}")
        for tape, w, m in zip(self.tapes, write, move):
            if tape.mode != "ro":
                tape.write(w)
            tape.move(m)
        for i, tape in enumerate(self.tapes):
            print(f"Tape {i}:")
            print(tape.visualize())
        self.current_state = new_state
    
    def run(self, max_step=10000):
        step = 0
        while(self.current_state != self.halt):
            self.step()
            step += 1
            if step > max_step:
                raise RuntimeError("Possible infinite loop")

class Tape(object):
    def __init__(self, blank, mode = "rw"):
        self.mem = {}
        self.head = 0
        self.blank = blank
        self.mode = mode
    
    def read(self):
        if self.mem and self.head in self.mem:
            return self.mem[self.head]
        else:
            return self.blank
    
    def write(self, x):
        if self.mode == "ro":
            raise RuntimeError("Input tape is read only")
        self.mem[self.head] = x
    
    def move(self, direction):
        if direction == 'L':
            self.head -= 1
        elif direction == 'R':
            self.head += 1
        elif direction == 'S':
            return
        else:
            raise ValueError("Invalid Direction")
        
    def visualize(self, window=10):
        lo = self.head - window
        hi = self.head + window

        cells = []
        for i in range(lo, hi + 1):
            val = self.mem.get(i, self.blank)
            if i == self.head:
                cells.append(f"[{val}]")
            else:
                cells.append(f" {val} ")

        return "".join(cells)

def getTm(encoded_tm):
    lines = encoded_tm.strip().splitlines()

    transitions = {}
    states = set()
    start = halt = ip_string = k = None
    for line in lines:
        line = line.strip()

        if not line:
            continue
        if line.startswith("k="):
            k = int(line.split("=")[1])
        elif line.startswith("start="):
            start = line.split("=")[1]
            states.add(start)
        elif line.startswith("halt="):
            halt = line.split("=")[1]
            states.add(halt)
        elif line.startswith("X="):
            ip_string = line.split("=")[1]
        else:
            left, right = [x.strip() for x in line.split("->")]
            parts = [p.strip() for p in left.split(",")]
            state = parts[0]
            states.add(state)
            symbols = tuple(parts[1:])
            if(len(symbols) != k):
                raise ValueError("Wrong number of read symbols")
            parts = [p.strip() for p in right.split(",")]
            next_state = parts[0]
            states.add(next_state)
            write_back = parts[1:1+k]
            if(len(write_back) != k):
                raise ValueError("Wrong number of write operations")
            head_movement = parts[1+k:]
            if(len(head_movement) != k):
                raise ValueError("Wrong number of head movements")
            transitions[(state, symbols)] = (next_state, write_back, head_movement)
    if None in (k, start, halt):
        raise ValueError("Missing TM header info")

    return TuringMachine(k=k, states=states, transitions=transitions, start=start, halt=halt), ip_string

        
try:      
    with open('./input.txt', 'r') as f:
        encoded_tm = f.read()
        tm, ip_string = getTm(encoded_tm)
    for i, ch in enumerate(ip_string):
        tm.tapes[0].mem[i] = ch
    tm.tapes[0].head = 0
    tm.run()
except FileNotFoundError:
    print("Error! The specified file could not be found")
except Exception as e:
    print(f"An error occured: {e}")
