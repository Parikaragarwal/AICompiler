from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import compiler_gym

# 1. Initialize your web API
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows any frontend to connect
    allow_credentials=True,
    allow_methods=["*"],  # Allows all types of requests (GET, POST, etc.)
    allow_headers=["*"],
)

# 2. Create the Compiler "Game" Environment
# "llvm-v0" tells it to use the LLVM compiler backend
env = compiler_gym.make("llvm-v0")

# 3. Create the /start endpoint
# When the frontend visits this URL, it runs the code below
@app.get("/start")
def start_compiler_game():
    
    # Load a default program into the compiler (a sorting algorithm called qsort)
    env.reset(benchmark="cbench-v1/qsort")
    
    # Ask the compiler for the current Intermediate Representation (IR) text
    current_code_text = env.observation.Ir()
    
    # Ask the compiler how many instructions are in this raw code
    instruction_count = env.observation.IrInstructionCount()
    
    # Send this data back to the frontend as a JSON package
    return {
        "message": "Compiler loaded successfully!",
        "starting_instructions": instruction_count,
        "code_text": current_code_text
    }

# 4. Create the /step endpoint
# This takes the name of an action (like "-loop-unroll") from the URL
@app.get("/step/{action_name}")
def step_compiler(action_name: str):
    try:
        # CompilerGym uses numbers (0, 1, 2) for actions, not text.
        # This line looks up the correct number for the text the frontend sent.
        action_index = env.action_space.flags.index(action_name)
    except ValueError:
        return {"error": f"Optimization '{action_name}' does not exist!"}
        
    # Tell CompilerGym to apply the optimization!
    # It returns 4 things: the new state, the reward, if it's done, and extra info.
    observation, reward, done, info = env.step(action_index)
    
    # Get the updated Intermediate Representation (IR) text
    new_code_text = env.observation.Ir()
    
    # Get the new instruction count
    new_instruction_count = env.observation.IrInstructionCount()
    
    # Send the results back to the frontend
    return {
        "action_taken": action_name,
        "reward": reward,                # Positive = code got smaller/faster!
        "new_instructions": new_instruction_count,
        "new_code_text": new_code_text,
        "action_had_no_effect": info.get("action_had_no_effect", False) 
    }