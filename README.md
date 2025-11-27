Ant Colony Optimization with GUI

A Python desktop application that demonstrates the Ant Colony
Optimization (ACO) algorithm for solving a simple Traveling
Salesman–type problem.

Users can add points manually or by clicking, and the application
visualizes: - The nodes (cities) - All pheromone trails between nodes -
The best (shortest) path found by the algorithm - Updated pheromone
levels after optimization

The app uses Tkinter for the GUI and Matplotlib for visualization.

Features

-   Click on the canvas to place points in a 20×20 coordinate system
-   Add points manually by entering X–Y coordinates
-   Run the Ant Colony Optimization algorithm
-   Visualize pheromone intensities on all edges
-   Display points and path connections
-   Clear all points and restart
-   Fixed-size GUI window (1400×825)

Requirements

-   numpy
-   matplotlib
-   tkinter (usually included with Python)

Install dependencies:

    pip install numpy matplotlib

Running the Application

Run the script with:

    python your_script_name.py

How to Use

Add Points

1.  Click on the canvas
2.  Or enter X/Y values and press “Add Point”

Run Optimization

Click Run ACO to compute: - Distance matrix
- ACO shortest path
- Pheromone visualization

Clear

Reset all points and the plot.

Visualization

-   Blue dots → points
-   Red-yellow lines → pheromone intensity
-   Green line → shortest path