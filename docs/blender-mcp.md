# Claude Code works live in Blender

The films of this kit do **not** need this: they run Blender in the background. It helps when you build a model together and want to see it grow.

We use the official **Blender MCP** of the Blender Lab (GPL-3.0-or-later). It is not copied here, take it from the source:
- Page: https://www.blender.org/lab/mcp-server/
- Source: https://projects.blender.org/lab/blender_mcp

It has two parts: an add-on inside Blender and a small server that Claude Code starts.

1. **Add-on** (Blender 5.1 or newer): Blender > Edit > Preferences > Get Extensions > Repositories > add the remote repository `https://lab.blender.org/`, then look for **MCP** and install it. Start its server in the add-on. It listens on port 9876 of your own PC.
2. **Server** (Python 3.10 or newer):
   ```
   pip install git+https://projects.blender.org/lab/blender_mcp.git
   ```
3. **Claude Code**, in this folder:
   ```
   claude mcp add blender -- blender-mcp
   ```
   Start Claude Code again, type `/mcp`, `blender` must be connected. Blender has to be open.

Other settings through the environment: `BLENDER_MCP_HOST`, `BLENDER_MCP_PORT` (9876), `BLENDER_PATH`.
**Not verified:** the line in step 3 on a fresh PC. If the page of Blender says something else, follow the page.

Good to know: the server runs Python code in your Blender. Save your file first, and only connect it on your own PC.
