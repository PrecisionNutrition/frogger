"""Entry point for running the GlassFrog MCP server as a module."""

from glassfrog_mcp.server import mcp

if __name__ == "__main__":
    mcp.run()
