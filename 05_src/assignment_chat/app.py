import gradio as gr
from agent import run_agent
from memory import create_memory, reset_memory

def chat(user_message: str, history: list, memory: list):
    history = history + [[user_message, None]]
    yield (
        "", 
        history, 
        memory,
        gr.update(interactive=False),
        gr.update(interactive=False),
    )

    response = run_agent(user_message, memory)

    history[-1][1] = response
    yield (
        "", 
        history, 
        memory,
        gr.update(interactive=True),
        gr.update(interactive=True),
    )


def reset(memory: list) -> tuple[list, list]:
    reset_memory(memory)
    return [], memory

CSS = """
#msg_input textarea {
    overflow-y: hidden !important;
    resize: none !important;
}
.gradio-container { max-width: 100% !important; padding: 0 !important; }
#chatbot { height: calc(100vh - 400px) !important; }
"""

with gr.Blocks(title="Capital Advisor",css=CSS) as demo:
    gr.Markdown(
        """
        # Capital Advisor
        ### Your business lending assistant
        Ask me about loan readiness, interest rates, lending concepts, or current market conditions.
        """
    )

    memory_state = gr.State(create_memory)

    chatbot = gr.Chatbot(
        label="Capital Advisor",
        height=500,
        show_label=False,
        elem_id="chatbot",
    )

    with gr.Row():
        msg_input = gr.Textbox(
            placeholder="Ask me anything about business lending",
            show_label=False,
            scale=10,
            lines=1,
            max_lines=6,
            elem_id="msg_input"
        )
        send_btn = gr.Button("Send", scale=1, variant="primary")
        clear_btn = gr.Button("Clear conversation", variant="secondary")

    send_btn.click(
        fn=chat,
        inputs=[msg_input, chatbot, memory_state],
        outputs=[msg_input, chatbot, memory_state, msg_input, send_btn],
    )

    msg_input.submit(
        fn=chat,
        inputs=[msg_input, chatbot, memory_state],
        outputs=[msg_input, chatbot, memory_state, msg_input, send_btn],
    )

    clear_btn.click(
        fn=reset,
        inputs=[memory_state],
        outputs=[chatbot, memory_state],
    )

if __name__ == "__main__":
    demo.launch()
