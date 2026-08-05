"""HTML rendering for IPython/Jupyter rich display.

Presentation depends on the domain, never the reverse. Program and CodeBlock are
imported for annotations only, so this module has no runtime edge back into the
package and `program` can import it at module level without a cycle.
"""

from html import escape
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from gcode_py.code_block import CodeBlock
    from gcode_py.program import Program

#: Blocks rendered before truncating. A deliberate choice: notebook output stays
#: skimmable, and the notice tells you how much was withheld.
MAX_DISPLAYED_BLOCKS = 10


def render_program_html(program: Program) -> str:
    """Return an HTML representation of the program for IPython/Jupyter.

    Only interpolated values are escaped; the surrounding tags are the template's
    own markup and must reach the notebook raw, or the output renders as text.
    """

    blocks = list(program)
    shown = blocks[:MAX_DISPLAYED_BLOCKS]
    hidden = len(blocks) - len(shown)

    html = f"<h3>{escape(program.name)}</h3>\n"
    html += "<pre>\n"
    for block in shown:
        html += render_codeblock_html(block) + "\n"
    html += "</pre>\n"

    if hidden:
        html += f"<p>... {hidden} more blocks</p>\n"

    return html


def render_codeblock_html(block: CodeBlock) -> str:
    """Return an HTML representation of a single block for IPython/Jupyter."""

    return f'<span class="codeblock">{escape(str(block))}</span>'
