import tkinter as tk
from tkinter import ttk
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ------------------ Ant Colony Optimization ------------------
class AntColony:
    def __init__(self, distances, n_ants=20, n_best=5, n_iterations=100, decay=0.5, alpha=1, beta=2):
        self.distances = distances
        self.pheromone = np.ones(self.distances.shape) / len(distances)
        self.n_ants = n_ants
        self.n_best = n_best
        self.n_iterations = n_iterations
        self.decay = decay
        self.alpha = alpha
        self.beta = beta

    def run(self):
        all_time_shortest_path = ("placeholder", np.inf)
        for _ in range(self.n_iterations):
            all_paths = self.gen_all_paths()
            self.spread_pheromone(all_paths, self.n_best)
            shortest_path = min(all_paths, key=lambda x: x[1])
            if shortest_path[1] < all_time_shortest_path[1]:
                all_time_shortest_path = shortest_path
            self.pheromone *= self.decay
        return all_time_shortest_path, self.pheromone

    def gen_path_dist(self, path):
        dist = 0
        for i in range(len(path)-1):
            dist += self.distances[path[i], path[i+1]]
        dist += self.distances[path[-1], path[0]]  # return to start
        return dist

    def gen_all_paths(self):
        all_paths = []
        for _ in range(self.n_ants):
            path = self.gen_path(0)
            dist = self.gen_path_dist(path)
            all_paths.append((path, dist))
        return all_paths

    def gen_path(self, start):
        path = [start]
        visited = set(path)
        while len(path) < len(self.distances):
            move_probs = self.move_probs(path[-1], visited)
            next_city = np.random.choice(range(len(self.distances)), 1, p=move_probs)[0]
            path.append(next_city)
            visited.add(next_city)
        return path

    def move_probs(self, current, visited):
        pheromone = np.copy(self.pheromone[current])
        pheromone[list(visited)] = 0
        heuristic = 1 / (self.distances[current] + 1e-10)
        prob = (pheromone ** self.alpha) * (heuristic ** self.beta)
        prob_sum = np.sum(prob)
        if prob_sum == 0:
            prob = np.ones(len(self.distances)) / len(self.distances)
        else:
            prob /= prob_sum
        return prob

    def spread_pheromone(self, all_paths, n_best):
        sorted_paths = sorted(all_paths, key=lambda x: x[1])
        for path, dist in sorted_paths[:n_best]:
            for i in range(len(path)-1):
                self.pheromone[path[i], path[i+1]] += 1.0 / dist
            self.pheromone[path[-1], path[0]] += 1.0 / dist

# ------------------ GUI App ------------------
class AntColonyApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Ant Colony Optimization")

        self.points = []

        # Main frame
        self.main_frame = tk.Frame(master)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # Left frame: input
        self.left_frame = tk.Frame(self.main_frame, width=600, height=600)
        self.left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Right frame: plot
        self.right_frame = tk.Frame(self.main_frame, width=600, height=600)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Canvas for clicks
        self.canvas_width = 600
        self.canvas_height = 600
        self.coord_max = 20  # logical coordinate system 0-20

        self.canvas = tk.Canvas(self.left_frame, width=self.canvas_width, height=self.canvas_height, bg="white")
        self.canvas.pack(pady=10)
        self.canvas.bind("<Button-1>", self.add_point_click)

        # Coordinate input
        coord_frame = tk.Frame(self.left_frame)
        coord_frame.pack(pady=5)
        tk.Label(coord_frame, text="X:").grid(row=0, column=0)
        tk.Label(coord_frame, text="Y:").grid(row=1, column=0)
        self.x_entry = tk.Entry(coord_frame, width=5)
        self.y_entry = tk.Entry(coord_frame, width=5)
        self.x_entry.grid(row=0, column=1)
        self.y_entry.grid(row=1, column=1)
        tk.Button(coord_frame, text="Add Point", command=self.add_point_entry).grid(row=2, column=0, columnspan=2, pady=5)

        # Run and Clear buttons
        self.run_button = tk.Button(self.left_frame, text="Run ACO", command=self.run_aco)
        self.run_button.pack(pady=5)

        self.clear_button = tk.Button(self.left_frame, text="Clear", command=self.clear_all)
        self.clear_button.pack(pady=5)

        # Matplotlib figure
        self.fig, self.ax = plt.subplots(figsize=(6,6))
        self.canvas_plot = FigureCanvasTkAgg(self.fig, master=self.right_frame)
        self.canvas_plot.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    # Click input
    def add_point_click(self, event):
        x = event.x / self.canvas_width * self.coord_max
        y = (self.canvas_height - event.y) / self.canvas_height * self.coord_max
        self.points.append((x, y))
        px = x / self.coord_max * self.canvas_width
        py = self.canvas_height - (y / self.coord_max * self.canvas_height)
        self.canvas.create_oval(px-5, py-5, px+5, py+5, fill="blue")

    # Entry input
    def add_point_entry(self):
        try:
            x = float(self.x_entry.get())
            y = float(self.y_entry.get())
            if 0 <= x <= self.coord_max and 0 <= y <= self.coord_max:
                self.points.append((x, y))
                px = x / self.coord_max * self.canvas_width
                py = self.canvas_height - (y / self.coord_max * self.canvas_height)
                self.canvas.create_oval(px-5, py-5, px+5, py+5, fill="blue")
            else:
                print(f"Coordinates must be between 0 and {self.coord_max}")
        except ValueError:
            print("Invalid coordinates!")

    # Run ACO
    def run_aco(self):
        if len(self.points) < 2:
            print("Add at least 2 points!")
            return

        coords = np.array(self.points)
        distances = np.sqrt(((coords[:, None, :] - coords[None, :, :]) ** 2).sum(axis=2))

        aco = AntColony(distances)
        shortest_path, pheromone = aco.run()

        self.ax.clear()
        self.ax.set_title(f"Shortest Path: {shortest_path[1]:.2f}")
        self.ax.set_xlim(0, self.coord_max)
        self.ax.set_ylim(0, self.coord_max)

        # Draw pheromone edges
        for i in range(len(coords)):
            for j in range(len(coords)):
                if i != j:
                    self.ax.plot([coords[i,0], coords[j,0]], [coords[i,1], coords[j,1]],
                                 color=plt.cm.hot(pheromone[i,j]/pheromone.max()), linewidth=2)

        # Draw points
        self.ax.scatter(coords[:,0], coords[:,1], color="blue", s=50)

        # Draw shortest path
        path = shortest_path[0] + [shortest_path[0][0]]  # close loop
        for i in range(len(path)-1):
            self.ax.plot([coords[path[i],0], coords[path[i+1],0]],
                         [coords[path[i],1], coords[path[i+1],1]],
                         color="green", linewidth=3)

        self.canvas_plot.draw()

    # Clear all points and plots
    def clear_all(self):
        self.points = []
        self.canvas.delete("all")
        self.ax.clear()
        self.ax.set_xlim(0, self.coord_max)
        self.ax.set_ylim(0, self.coord_max)
        self.canvas_plot.draw()


# ------------------ Run App ------------------
if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("1400x825")  # Big enough window for both panels
    root.resizable(False, False)  # Disable resizing (width=False, height=False)

    app = AntColonyApp(root)
    root.mainloop()
