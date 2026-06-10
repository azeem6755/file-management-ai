import os
import sys
import json
from openai import OpenAI
from dotenv import load_dotenv
import fs_tools

# Load environment configuration
load_dotenv()

base_url = os.getenv("LM_STUDIO_URL", "http://localhost:1234/v1")
api_key = os.getenv("LM_STUDIO_API_KEY", "lm-studio")

client = OpenAI(base_url=base_url, api_key=api_key)

# Auto-detect the loaded model name from LM Studio
try:
    models = client.models.list()
    model_name = models.data[0].id
except Exception:
    model_name = os.getenv("LM_STUDIO_MODEL", "local-model")

# Define functions for LLM mapping
available_functions = {
    "list_files": fs_tools.list_files,
    "read_file": fs_tools.read_file,
    "write_file": fs_tools.write_file,
    "search_in_file": fs_tools.search_in_file
}

# Define OpenAI function calling tool schemas compatible with LM Studio
tools = [
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "Lists all files in a directory (relative to the sandbox root) and returns their metadata. Supports filtering by file extension.",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "The directory path to list (e.g. 'resumes', '.')."
                    },
                    "extension": {
                        "type": "string",
                        "description": "Optional file extension to filter by (e.g., '.pdf', '.docx', '.pptx', '.txt')."
                    }
                },
                "required": ["directory"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Reads and extracts raw text content and metadata from a PDF, DOCX, PPTX, or TXT file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "The relative path to the file to read (e.g. 'resumes/resume_john_doe.txt')."
                    }
                },
                "required": ["filepath"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Writes text content to a local file. Useful for saving summaries, notes, or analytical reports. Creates parent directories if missing.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "The relative path where content should be written (e.g. 'outputs/summary.txt')."
                    },
                    "content": {
                        "type": "string",
                        "description": "The exact string content to write."
                    }
                },
                "required": ["filepath", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_in_file",
            "description": "Performs a case-insensitive search for a keyword in a file and returns matching lines with context.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "The file to search inside (e.g. 'resumes/resume_john_doe.txt')."
                    },
                    "keyword": {
                        "type": "string",
                        "description": "The search term or keyword."
                    }
                },
                "required": ["filepath", "keyword"]
            }
        }
    }
]

def ask_assistant(query: str, history=None):
    """
    Executes a multi-turn conversation with tool routing and auto-correction capabilities.
    """
    if history is None:
        history = [
            {
                "role": "system",
                "content": (
                    "You are a helpful, sandboxed AI File Assistant. You have access to local file utilities "
                    "to list directories, read/parse resumes (TXT, PDF, DOCX, PPTX), search for terms, and write outputs. "
                    "Always use these tools to inspect the file system and files before answering questions. "
                    "If a tool returns an error (e.g., File Not Found), self-correct (for example, list directory "
                    "to check spelling) and retry. Always write analytical summaries to files when requested."
                )
            }
        ]
        
    history.append({"role": "user", "content": query})
    
    max_iterations = 20
    for iteration in range(max_iterations):
        try:
            response = client.chat.completions.create(
                model=model_name,
                messages=history,
                tools=tools,
                tool_choice="auto"
            )
        except Exception as e:
            err_msg = f"Error communicating with LM Studio model '{model_name}': {str(e)}"
            print(f"DEBUG: {err_msg}")
            return err_msg, history
            
        choice = response.choices[0]
        assistant_message = choice.message
        
        # Serialize response to ensure dict compatibility
        msg_dict = {"role": "assistant"}
        if assistant_message.content:
            msg_dict["content"] = assistant_message.content
        if assistant_message.tool_calls:
            msg_dict["tool_calls"] = [
                {
                    "id": tc.id,
                    "type": tc.type,
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                } for tc in assistant_message.tool_calls
            ]
            
        history.append(msg_dict)
        
        if not assistant_message.tool_calls:
            # Final reply achieved
            break
            
        print(f"\n[Agent Reasoning] Requested {len(assistant_message.tool_calls)} action(s)...")
        for tool_call in assistant_message.tool_calls:
            func_name = tool_call.function.name
            func_args_str = tool_call.function.arguments
            
            print(f"  -> Calling tool '{func_name}' with parameters: {func_args_str}")
            
            func = available_functions.get(func_name)
            if not func:
                result = {"status": "error", "message": f"Tool '{func_name}' is not registered."}
            else:
                try:
                    args = json.loads(func_args_str)
                    result = func(**args)
                except Exception as ex:
                    result = {"status": "error", "message": f"Failed to execute tool: {str(ex)}"}
            
            # Print condensed result preview
            res_preview = str(result)
            if len(res_preview) > 120:
                res_preview = res_preview[:120] + "..."
            print(f"  <- Tool response: {res_preview}")
            
            # Add tool output to history
            history.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": func_name,
                "content": json.dumps(result)
            })
            
    final_reply = history[-1].get("content") or "Query processed successfully."
    return final_reply, history

def main():
    # If arguments are passed, run in one-shot CLI mode
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        print(f"Executing query: '{query}'\n")
        reply, _ = ask_assistant(query)
        print("\n--- Assistant Reply ---")
        print(reply)
        print("-----------------------")
        return

    print("==================================================")
    print("      AI FILE ASSISTANT (LM STUDIO LOCAL)         ")
    print("==================================================")
    print(f"Connected to LM Studio at: {base_url}")
    print(f"Detected Active Model: {model_name}")
    print("Type 'exit' or 'quit' to exit.")
    print("==================================================\n")
    
    history = None
    while True:
        try:
            user_input = input("You > ").strip()
            if not user_input:
                continue
            if user_input.lower() in ["exit", "quit"]:
                print("Goodbye!")
                break
                
            reply, history = ask_assistant(user_input, history)
            print(f"\nAssistant > {reply}\n")
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break

if __name__ == "__main__":
    main()
