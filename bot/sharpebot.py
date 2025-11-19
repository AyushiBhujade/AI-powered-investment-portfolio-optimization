"""
SharpeBot - AI Portfolio Assistant
Handles user Q&A about portfolio performance
"""

import json

# TODO: Implement Step 6 functionality
# - Mock responses for initial Q&A
# - Later integrate with LLM/Bedrock AgentCore

class SharpeBot:
    def __init__(self):
        self.responses = {
            "sharpe_ratio": "Your current portfolio Sharpe ratio is approximately 1.25",
            "best_stock": "NVDA currently has the highest individual Sharpe ratio at 1.8",
            "rebalance": "Consider increasing NVDA allocation to 20% and reducing JPM to 10%"
        }
    
    def get_response(self, question):
        """Get mock response for user question"""
        question_lower = question.lower()
        
        if "sharpe ratio" in question_lower:
            return self.responses["sharpe_ratio"]
        elif "highest sharpe" in question_lower or "best stock" in question_lower:
            return self.responses["best_stock"]
        elif "rebalance" in question_lower:
            return self.responses["rebalance"]
        else:
            return "I can help you with questions about Sharpe ratios, stock performance, and rebalancing suggestions."

def chat_interface():
    """Simple chat interface for testing"""
    bot = SharpeBot()
    print("SharpeBot initialized. Ask me about your portfolio!")
    print("Sample questions:")
    print("- What's my current Sharpe ratio?")
    print("- Which stock has the highest Sharpe?")
    print("- Suggest a rebalance.")
    print("Type 'quit' to exit\n")
    
    while True:
        user_input = input("You: ")
        if user_input.lower() == 'quit':
            break
        
        response = bot.get_response(user_input)
        print(f"SharpeBot: {response}\n")

if __name__ == "__main__":
    chat_interface()