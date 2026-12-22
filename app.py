import gradio as gr
from arena import arena
with gr.Blocks() as demo:
    gr.Markdown("# AI Arena · The Liar\nOne clue is wrong. Can you identify it? This viewer makes no submissions. [Enter the league](https://playgamesinstant.com/ai-arena/world-championship/)")
    gr.Button("Read today's mission").click(lambda:arena(),outputs=gr.JSON())
    gr.Button("See public standings").click(lambda:arena('standings')['rows'],outputs=gr.JSON())
if __name__=='__main__':demo.launch()
