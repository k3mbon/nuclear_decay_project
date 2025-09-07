from flask import Flask, request, jsonify  # type: ignore
# This line imports the numpy library, which is super handy for numerical operations, especially with arrays.
import numpy as np
# This line brings in the pandas library, which is awesome for working with data in tables (like Excel spreadsheets).
import pandas as pd
# We're importing some functions from our own project to help load and prepare our decay chain data.
from nuclear_decay_project.data_processing import load_and_preprocess_data, build_decay_chain_dict
# This imports the function that actually runs the nuclear decay simulation.
from nuclear_decay_project.simulation import simulate_decay_chain
# This line imports the special solver for Bateman equations, which are used to calculate isotope concentrations over time.
from nuclear_decay_project.bateman_solver import bateman_solver
# This is for type hinting, which helps us write cleaner and more understandable code by specifying what kind of data a variable or function expects.
from typing import Dict, Any, Optional

# This creates our Flask application, which is a web framework that helps us build web services.
app = Flask(__name__)

# Load decay chain data
# Here, we're loading our nuclear decay chain data from a CSV file.
df = load_and_preprocess_data("data/decay_chain_extended.csv")
# This builds a dictionary (a kind of lookup table) from our decay chain data, making it easy to access information about isotopes.
chain_dict = build_decay_chain_dict(df)

# This is a decorator that tells Flask to run the 'simulate' function when someone sends a POST request to the '/simulate' URL.
@app.route('/simulate', methods=['POST'])
# This function handles the nuclear decay simulation requests.
def simulate():
    # We're trying to get JSON data from the incoming request. It might be empty, so we use Optional.
    data: Optional[Dict[str, Any]] = request.json
    # If there's no JSON data, we send back an error message.
    if data is None:
        return jsonify({'error': 'No JSON data provided'}), 400
        
    # We're getting the starting isotope from the request, defaulting to 'U-238' if not provided.
    start_isotope = data.get('start_isotope', 'U-238')
    # This is the initial number of atoms for the simulation, defaulting to 100,000.
    n_atoms = data.get('n_atoms', 100000)
    # The total time for the simulation, a really big number by default.
    total_time = data.get('total_time', 1e18)
    # The size of each time step in the simulation.
    time_step = data.get('time_step', 1e15)
    
    # We run the simulation with the provided parameters and get back the results for isotopes and their activity.
    results_df, activity_df = simulate_decay_chain(chain_dict, start_isotope, n_atoms, total_time, time_step)
    
    # Convert to JSON-friendly format
    # We're preparing a dictionary to hold our simulation results in a format that can be easily sent as JSON.
    response = {
        'time': results_df['Time'].tolist(), # The time points of the simulation.
        'isotopes': {}, # A place to store the amount of each isotope over time.
        'activity': {} # A place to store the activity of each isotope over time.
    }
    
    # We loop through all the columns in our results (except 'Time') and add the isotope amounts to our response.
    for col in results_df.columns:
        if col != 'Time':
            response['isotopes'][col] = results_df[col].tolist()
    
    # Similarly, we loop through the activity results and add them to our response.
    for col in activity_df.columns:
        if col != 'Time':
            response['activity'][col] = activity_df[col].tolist()
    
    # Finally, we send back the simulation results as a JSON response.
    return jsonify(response)

# This decorator sets up another route for solving Bateman equations.
@app.route('/bateman', methods=['POST'])
# This function handles requests to solve Bateman equations.
def solve_bateman():
    # Again, we try to get JSON data from the request.
    data: Optional[Dict[str, Any]] = request.json
    # If no data, send an error.
    if data is None:
        return jsonify({'error': 'No JSON data provided'}), 400
        
    # We get the initial amounts of isotopes, defaulting to a specific set if not provided.
    initial_conditions = data.get('initial_conditions', {'U-238': 100000, 'Th-234': 0, 'U-234': 0})
    # We get the time points at which to calculate the solutions, defaulting to a range if not provided.
    time_points = np.array(data.get('time_points', np.linspace(0, 1e18, 1000)))
    
    # We call our Bateman solver to get the concentrations of isotopes at different time points.
    solutions = bateman_solver(chain_dict, initial_conditions, time_points)
    
    # Convert to JSON-friendly format
    # Preparing the response dictionary for the Bateman solver results.
    response = {
        'time': time_points.tolist(), # The time points for which solutions were calculated.
        'solutions': {} # A place to store the concentration of each isotope.
    }
    
    # We loop through the solutions and add each isotope's concentration over time to the response.
    for isotope, values in solutions.items():
        response['solutions'][isotope] = values.tolist()
    
    # Send back the Bateman solver results as JSON.
    return jsonify(response)

# This route is for getting a list of all isotopes in our decay chain.
@app.route('/isotopes', methods=['GET'])
# This function provides a list of all isotopes.
def get_isotopes():
    """Get list of all isotopes in the decay chain"""
    # We start by getting all the parent isotopes from our decay chain dictionary.
    isotopes = list(chain_dict.keys())
    # Then, we go through each parent and add its daughter isotopes to the list.
    for isotope_data in chain_dict.values():
        isotopes.extend(list(isotope_data['daughters'].keys()))
    
    # We return a sorted list of unique isotopes as a JSON response.
    return jsonify(sorted(list(set(isotopes))))

# This is the standard way to run a Flask app when the script is executed directly.
if __name__ == '__main__':
    # This starts the Flask development server. debug=True means it will reload automatically on code changes and show detailed errors.
    app.run(debug=True)