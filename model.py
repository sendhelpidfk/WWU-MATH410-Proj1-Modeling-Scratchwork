import csv
import array
import numpy as np
from matplotlib import pyplot as plt
from matplotlib import ticker

class PuzzleDataEntry:
    solution_id: int
    student_id: int
    puzzle_description: str
    finished: bool
    piece_count: int
    solve_time_min: int
    is_group: bool
    def __init__(self, sol_id, stu, puz, fin, pie, sol, gro):
        self.solution_id = sol_id
        self.student_id = stu
        self.puzzle_description = puz
        self.finished = fin == "Yes"
        self.piece_count = int(pie)
        self.solve_time_min = int(sol)
        self.is_group = gro == 1
    def __getitem__(self, key):
        if isinstance(key, str):
            # Handle custom key types (e.g., string keys)
            if key == "solution_id":
                return self.solution_id
            elif key == "student_id":
                return self.student_id
            elif key == 'puzzle_description':
                return self.puzzle_description
            elif key == 'finished':
                return self.finished
            elif key == "piece_count":
                return self.piece_count
            elif key == "solve_time_min":
                return self.solve_time_min
            else:
                raise KeyError(f"Invalid or unimplemented key: {key}")
        else:
            raise TypeError("Unimplemented type passed as key")
    def print(self):
        if self.finished:
            print(
                f"? - Solve {self.solution_id} by student {self.student_id} on {self.piece_count}-piece \'{self.puzzle_description}\' puzzle success in {self.solve_time_min} minutes"
                  )
        else:
            print(
                f"! - Solve {self.solution_id} by student {self.student_id} on {self.piece_count}-piece \'{self.puzzle_description}\' puzzle failure in {self.solve_time_min} minutes"
                  )

puzzle_data = []

#read out data to objects
with open('PuzzleDataReady.csv', encoding="utf8") as f:
    f = csv.reader(f)
    next(f) #ignore header
    counter: int = 0 #stupid hack because i'm tired
    for row in f:
        puzzle_data.append(PuzzleDataEntry(counter, row[0], row[1], row[2], row[3], row[4], row[5]))
        counter += 1

#completely undo any benefit of using objects by immediately slapping them into np arrays for optimization
#aka 'it's real bodging hours'
student_ids: np.array = np.array([])
piece_counts: np.array = np.array([])
solve_times_min: np.array = np.array([])

blacklist = [57]

for solve in puzzle_data:
    if solve.finished and not(solve.solution_id in blacklist):
        solve.print()
        student_ids = np.append(student_ids, solve.student_id)
        piece_counts = np.append(piece_counts, solve.piece_count)
        solve_times_min = np.append(solve_times_min, solve.solve_time_min)
canon_x_axis = None
canon_y_axis = None

def set_canon_graph_data(newx: np.array, newy: np.array):
    """Defines the current 'canon' graph space. 
    Yes this is the worst thing ever and no I don't really care."""
    global canon_x_axis
    global canon_y_axis
    canon_x_axis = newx
    canon_y_axis = newy



def fluctuation(data: np.array):
    mean = np.mean(data)
    output = data
    for entry in output:
        entry -= mean
    return output

def least_squares_naive(t):
    return (0.39311383002784683 * t) - 6.2541254047221315

def least_squares_exp(t):
    return (10 ** -1.4239364536181753) * (t ** 1.379028228965725)

def error(function, x_axis, y_axis) -> float:
    """Returns the error between a model and the real data."""
    return (function(x_axis) - y_axis) / (y_axis)

def calc_least_squares(x, y):
    #commented out terrible stackoverflow abuse approach
    #return np.linalg.lstsq(np.vstack([x, np.ones(len(x))]).T, y, rcond=None)[0]
    x_std = np.std(x)
    y_std = np.std(y)
    x_mean = np.mean(x)
    y_mean = np.mean(y)
    slope = (np.corrcoef(x, y)[0][1]) * (y_std/x_std)
    y_inter = y_mean - (x_mean * slope)
    print(np.corrcoef(x, y)[0][1])
    print("Graph data:")
    print(slope)
    return (slope, y_inter)

def add_least_squares_model(x, y, label):
    print("Model: " + label)
    print(x)
    print(y)
    leastsquares = calc_least_squares(x, y)
    print("Model: ")
    print(leastsquares[0])
    print(leastsquares[1])
    tempspace = np.linspace(x[0], x[len(x) - 1])
    ax[0].plot(tempspace, (leastsquares[0] * tempspace) + leastsquares[1], label=label)

def add_model(model, x_axis, y_axis, label, color):
    """Adds a model to both graphs."""
    x = np.linspace(x_axis[0], x_axis[len(x_axis) - 1], 100)
    set_canon_graph_data(x_axis, y_axis)
    ax[0].plot(x, model(x), color=color, label=label)
    ax[1].plot(x_axis, error_v(model, x_axis, y_axis), linestyle="dashed", color=color, label=label)


fig, ax = plt.subplots(1, 2)
error_v = np.vectorize(error)
least_squares_exp_v = np.vectorize(least_squares_exp)

#x = np.linspace(0, 1000)

#ax[0].plot('piece_count', 'solve_time_min', data=puzzle_data)
#ax[0].plot(piece_counts, solve_times_min, marker='o', ls='', label="successful solves")
pc_lg = np.log10(piece_counts)
st_lg = np.log10(solve_times_min)
set_canon_graph_data(pc_lg, st_lg)
#add_least_squares_model(pc_lg, st_lg, "log-log least squares model")
add_least_squares_model(piece_counts, solve_times_min, "naive linear model [exclude outlier]")
ax[0].plot(piece_counts, solve_times_min, marker='o', ls='', label="successful solves")
predicted = least_squares_naive(piece_counts)
errors = solve_times_min - predicted
sq_errors = np.square(errors)
print("Squared errors: ", np.mean(sq_errors))
ax[1].plot(piece_counts, sq_errors, marker='o', ls='', label="least squares naive model error")
x = np.linspace(50, 1000, 250)
#ax[0].plot(x, (10 ** -1.4239364536181753) * (x ** 1.379028228965725), label = "least squares exponential model [exclude outlier]")
#ax[0].plot(pc_lg, st_lg, marker='o', ls='', label="successful solves [log-log]")

# model graph formatting
ax[0].set_xlabel("piece count")
ax[0].set_ylabel("solve time [min]")
ax[0].legend()
#ax[0].set_yticks(np.arange(0, 1000, 10), minor=True)
#ax[0].tick_params(axis='y', length=1, direction='in', width=.05, grid_color='gray')
# error graph formatting
ax[1].set_xlabel("piece count")
ax[1].set_ylabel("model error")
#ax[1].set_ylim(-.2, .2)
#ax[1].yaxis.set_major_formatter(ticker.PercentFormatter(xmax=1))

ax[1].grid('on')
ax[1].legend()
plt.show()
