# app.py
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from retell import Retell
import uvicorn
import os

app = FastAPI()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

from dotenv import load_dotenv
load_dotenv()

# Retell setup
api = os.getenv('RETELL_API_KEY')
retell_client = Retell(api_key=api)

# Request model
class CallRequest(BaseModel):
    to_number: str

# HTML frontend
@app.get("/", response_class=HTMLResponse)
async def serve_ui():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="UTF-8" />
      <title>AI Voice Agent</title>
      <style>
        body { font-family: sans-serif; text-align: center; padding: 50px; background: #f7f7f7; }
        input, button { padding: 10px; font-size: 16px; }
        #status { margin-top: 20px; font-weight: bold; }
      </style>
      <!-- Load Retell SDK -->
      <script src="https://cdn.retellai.com/retell-sdk/v1"></script>
    </head>
    <body>
      <h1>AI Voice Agent</h1>
      <input type="text" id="phone" placeholder="Enter phone number e.g. +923151234567" />
      <button onclick="makeCall()">Call Now</button>
      <p id="status"></p>

      <script>
        async function makeCall() {
          const phone = document.getElementById('phone').value;
          const status = document.getElementById('status');
          if (!phone.startsWith('+')) {
            status.textContent = "Phone number must include country code (e.g. +92...)";
            return;
          }

          status.textContent = "Calling...";

          try {
            const res = await fetch('/start-call', {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ to_number: phone })
            });

            const data = await res.json();
            if (data.status === "success") {
              status.textContent = "Call initiated!";
              
              if (window.Retell) {
                window.Retell.initCall({ agentId: "40bdff3045581e18ff1aa1b19a" });
              } else {
                console.warn("Retell SDK not loaded");
              }

            } else {
              status.textContent = "Error: " + data.message;
            }
          } catch (err) {
            status.textContent = "Request failed: " + err.message;
          }
        }
      </script>
    </body>
    </html>
    """

# API endpoint
@app.post("/start-call")
def start_call(data: CallRequest):
    try:
        response = retell_client.call.create_phone_call(
            from_number="+13864338061",
            to_number=data.to_number
        )
        return {"status": "success", "response": response}
    except Exception as e:
        return {"status": "error", "message": str(e)}

# Run it
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8069)
