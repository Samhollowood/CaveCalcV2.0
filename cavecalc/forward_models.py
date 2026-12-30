"""Allows multiple models to be run in sequence and handles model IO. For most
use-cases, cavecalc Models should be run using the ForwardModels class.

Classes defined here:
    ForwardModels
    
Functions defined here:
    run_a_model
    run_async
    run_linear
"""

# built-in modules
import io
import os
import pandas as pd
import multiprocessing as mp
import pickle
# my modules
import cavecalc.caves as ccv
import cavecalc.util as ccu
from cavecalc.setter import SettingsObject, SettingsMaker
from copy import deepcopy
import gc
import cavecalc.analyse as cca

def run_a_model(SO):
    """Run a single cavecalc model.
    
    Args:
        SO (SettingsObject): A SettingsObject describing model input.
    Returns:
        (r, id) where r is the model results dict and id is the 'id' parameter
        in settings. If the model raises an error, (None, id) is returned.
    """
    
    i = SO.id
    try:
        sim = ccv.Simulator(SO.dict(), i)
        r = sim.run()
    except Exception as e:  # usually PHREEQC not converging
        message = ' '.join(str(e).split())[:200]
        print("Model %i did not work, so it is left out. %s" % (i, message))
        gc.collect()
        return (None, i)
    print("Model %i complete." % i)
    del sim
    gc.collect()  # Manually trigger garbage collection to free memory
    return (r, i)
        
def run_async(SO_list):
    """Run multiple models in parallel.
    
    Each model runs in its own process. On Windows and Mac, scripts that use
    this must start with: if __name__ == '__main__':
    
    Args:
        SO_list: A list SettingsObjects, e.g. from a SettingsMaker
    Returns:
        A list of (r, id) tuples. r is the model results dict and id is the 
        'id' parameter in the settings dict.
    """
    
    # start each process in the current (output) directory
    with mp.Pool(initializer=os.chdir, initargs=(os.getcwd(),)) as pool:
        results = [pool.apply_async(run_a_model, (e,)) for e in SO_list]
        r = [res.get() for res in results]
    r2 = sorted(r, key=lambda tup: tup[1]) # sort by model id
    return r2
    
def run_linear(SO_list):
    """Runs multiple models in sequence.
    
    Args:
        SO_list: A list SettingsObjects, e.g. from a SettingsMaker
    Returns:
        A list of (r, id) tuples. r is the model results dict and id is the 
        'id' parameter in the settings dict.
    """    
    
    return [run_a_model(e) for e in SO_list]


class ForwardModels(object):
    """Runs Cavecalc models.
    
    Handles generation and checking of settings suites, and saving of bundled
    model output. This class provides a flexible interface to cavecalc.caves 
    (the module which actually runs the models), and is the preferred method 
    of running models.
    """
    
    def __init__(self, settings=None, output_dir=None):
        """Initialise the object and process settings.
        
        Args:
            settings (SO): Model input parameters. See defaults.txt for 
                             options.
            settings_file: If no settings arg is given, settings may be loaded
                           from a file.
            output_dir: (Optional) Specify path to directory for saving files.
                        By default, files are saved to the current directory.
        """
        
        self.done_input = []
        self.done_results = []
        
        # Get settings objects
        if settings:    
            self.input = SettingsMaker(**settings).settings()
        else:           
            self.input = SettingsMaker().settings()


        if output_dir:  
            if not os.path.isdir(output_dir): 
                os.makedirs(output_dir, exist_ok=True)  # Create nested dirs safely
            self.output_dir = output_dir
        else: self.output_dir=os.getcwd()



    def _check_previous_saves(self, interactive=False, use_by_default=True):
        """Checks output directory for existing output and prompts the user
        to decide whether they want to use it or not."""
        
        def dict_find(SO, list_of_SOs):
            for i, s in enumerate(list_of_SOs):
                # check keys are equal
                if SO.dict().keys() != s.dict().keys():
                    continue

                # check all values are equal
                equal = True
                for k, v in SO.dict().items():
                    if v != s.dict()[k]:
                        equal = False
                if equal:
                    return i
            return None 
        
        try:
            with open(os.path.join(self.output_dir, 'settings.pkl'), 'rb') as f:
                prev_input = pickle.load(f)
                
            with open(os.path.join(self.output_dir, 'results.pkl'), 'rb') as f:
                prev_results = pickle.load(f)
        except FileNotFoundError:
            return

        if (prev_input is None) or (prev_results is None):
            return
        
        new_input = []
        done_input = []
        done_results = []
        
        for s in self.input:
            i = dict_find(s, prev_input)
            if i is None:
                new_input.append(s)
            else:
                done_input.append(prev_input[i])
                done_results.append(prev_results[i])

        print("Previous model output detected for selected input settings.")
        
        if interactive == True:
            a = ''
            while a == '':
                print( "%i out of %i models appear to be repeated." % 
                       (len(done_input), len(self.input)))
                a = input("Re-use old output for these models (y/n)? ")
                if a.capitalize() == 'Y':
                    reuse = True
                elif a.capitalize() == 'N':
                    reuse = False
                else:
                    a = ''
                
        else:
            print("%i out of %i models are repeats." % 
                       (len(done_input), len(self.input)))
            if use_by_default:
                print("Re-using old calculations where available.")
            else:
                print("Re-running all models")
            reuse = use_by_default
        
        if reuse:
            self.input = new_input
            self.done_input = done_input
            self.done_results = done_results

    def run_models(self, mode='Serial', **kwargs):
        """Run models for all parameter sets loaded into the object. Output is
        added to self.results as a list of (r, id) tuples."""
        
        for setting in self.input:
            if hasattr(setting, "dict"):
                setting_dict = setting.dict()
                user_filepath = setting_dict.get('user_filepath')
                    
                if user_filepath:  # Ensures it's defined and not an empty string 
                    print("CDA is initialized!") 
                    break  # Exit loop after the first confirmation

            
        
        # Stop now if any model cannot be run
        for setting in self.input:
            ccv.check_reprecip(setting.dict())
        
        # CDA: check the measured data and output folder before running models
        cda_ready = True
        for setting in self.input:
            user_filepath = setting.get('user_filepath')
            if user_filepath:
                # use the full path, as models run from inside output_dir
                setting.set(user_filepath=os.path.abspath(user_filepath))
        paths = {setting.get('user_filepath') for setting in self.input} - {'', None}
        if len(paths) > 1:
            raise ValueError("CDA: use one measured data file per output folder.")
        for path in paths:
            cda_ready = ccu.prepare_CDA(path, self.output_dir)
        
        if paths and mode.capitalize() == 'Parallel':
            print("The CDA writes to shared files, so models will run one at a time.")
            mode = 'Serial'
        
        # Saved models are only re-used if their CDA results are saved too
        if cda_ready:
            self._check_previous_saves(**kwargs)
        ret_dir = os.getcwd()
        print("Models to run:\t%s" % len(self.input))
        
        try:
            os.chdir(self.output_dir)
            if mode.capitalize() == 'Serial':  # Run models in order
                results = run_linear(self.input)
            elif mode.capitalize() == 'Parallel':  # Run models multithreaded
                results = run_async(self.input)
            else:
                raise ValueError("Mode not recognised. Use serial / parallel")
            
            # Leave out any models that did not work, and keep the rest
            worked = [r is not None for (r, i) in results]
            if results and not any(worked) and not self.done_results:
                raise RuntimeError("None of the models worked. See the "
                    "messages above.")
            if not all(worked):
                print("%i of %i models did not work and are left out of the "
                    "results." % (worked.count(False), len(worked)))
            self.results = [r for r, ok in zip(results, worked) if ok]
            self.input = [s for s, ok in zip(self.input, worked) if ok]
            
            # Add re-used output, if any
            self.results.extend(self.done_results)
            self.input.extend(self.done_input)
            
            # Handle user_filepath logic if it exists in settings
            
        finally:
            os.chdir(ret_dir)

    def save(self):
        """
        Save results and settings data to a single .csv file.
        """
        # Ensure the output directory exists
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

        # Save input settings and results as pickle files
        with open(os.path.join(self.output_dir, 'settings.pkl'), 'wb') as f:
            pickle.dump(self.input, f)

        with open(os.path.join(self.output_dir, 'results.pkl'), 'wb') as f:
            pickle.dump(self.results, f)

        # Load results and settings from pickle files
        results_path = os.path.join(self.output_dir, 'results.pkl')
        settings_path = os.path.join(self.output_dir, 'settings.pkl')

        if not os.path.exists(results_path) or not os.path.exists(settings_path):
            raise FileNotFoundError("Results or settings pickle files not found. Save them first before extracting values.")

        with open(results_path, 'rb') as f:
            results = pickle.load(f)

        with open(settings_path, 'rb') as f:
            settings = pickle.load(f)

        # Prepare a list for expanded rows
        expanded_rows = []
        model_index = 1

        # Loop through results and settings together
        for model_output, setting in zip(results, settings):
            model_dict = model_output[0]  # Assuming each model_output is a tuple where the first element is a dictionary
            settings_dict = setting.dict()  # Assuming `dict()` method exists for settings objects

            # Expand list outputs into separate rows
            row_template = settings_dict.copy()  # Base row with settings
            row_template["Model"] = f"Model_{model_index}"

            # Create rows for each key in model_dict
            max_list_length = max((len(value) if isinstance(value, list) else 1 for value in model_dict.values()))
            for i in range(max_list_length):
                row = row_template.copy()
                for key, value in model_dict.items():
                    if isinstance(value, list):
                        row[key] = value[i] if i < len(value) else None
                    else:
                        row[key] = value
                expanded_rows.append(row)

            model_index += 1

        self._save_results_table(pd.DataFrame(expanded_rows), list(settings_dict))
        # Print the full absolute output directory path
        full_output_dir = os.path.abspath(self.output_dir)
        print(f"Results and settings have been saved in: {full_output_dir}")
        
        # Handle user_filepath logic if it exists in settings
        extracted_values = {}
        for setting in self.input:
            if hasattr(setting, "dict"):
                setting_dict = setting.dict()
                extracted_values['user_filepath'] = setting_dict.get('user_filepath')

        # Check if user_filepath exists and is a string
        user_filepath = extracted_values.get('user_filepath')
        if isinstance(user_filepath, str):
            try:
                # Perform additional logic for cavecalc.analyse
                e = cca.CDAPlotter()
                dir1 = user_filepath
                dir2 = os.path.join(self.output_dir, 'CDA_Results')  # Example for dir2
                e.plot_CDA(dir1, dir2)
                print("Plotting completed successfully.")
            except Exception:
                print("CDA not initialized or no matches: No CDA plots generated.")

           
    

        
    def _save_results_table(self, new, setting_names):
        """Add models to settings_results.csv without repeating any.
        
        Models already in the file are kept. If a model with the same settings
        is saved again, it replaces the earlier copy. Models are numbered in
        the order they appear.
        
        Args:
            new (DataFrame): One row per step of each model.
            setting_names (list): Names of the columns that hold settings.
        """
        
        path = os.path.join(self.output_dir, 'settings_results.csv')
        
        if os.path.exists(path):
            # work with text, so that saved numbers are not altered
            as_text = dict(dtype=str, keep_default_na=False)
            new = pd.read_csv(io.StringIO(new.to_csv(index=False)), **as_text)
            try:
                old = pd.read_csv(path, **as_text)
                names = [n for n in setting_names if n in old.columns]
                if 'step_desc' not in old.columns or not names:
                    raise ValueError
            except ValueError:  # not readable as a CaveCalc results table
                backup = os.path.join(self.output_dir, 'settings_results_old.csv')
                os.replace(path, backup)
                print("settings_results.csv could not be read, so it was "
                      "renamed settings_results_old.csv")
            else:
                saved = set(new[names].itertuples(index=False, name=None))
                repeat = [row in saved for row in
                          old[names].itertuples(index=False, name=None)]
                old = old[[not r for r in repeat]]
                new = pd.concat([old, new], ignore_index=True).fillna('')
                # every model starts with the 'initial_water' step
                number = (new['step_desc'] == 'initial_water').cumsum()
                new['Model'] = ['Model_%i' % n for n in number]
        
        new.to_csv(path, index=False)
    
    def _debug(self, i):
        """Runs the specified model and saves the pq_input_log file for 
        debugging. The input log file may be run directly by PHREEQC.
        
        Args:
            i: Index position in self.input to re-run in debug mode.
        """
        s_debug = self.input[i]
        s_debug.set(phreeqc_log_file=True)
        
        dbug = ccv.Simulator(s_debug, id=i)
        dbug.run()
 
