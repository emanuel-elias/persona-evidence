"""Sphinx configuration. Build both languages with: python docs/build.py"""

portuguese = tags.has("pt")  # noqa: F821  (Sphinx defines tags)
language = "pt_BR" if portuguese else "en"

project = "Persona Evidence"
author = "Emanuel Elias"
copyright = "2027, Emanuel Elias"

extensions = [
    "myst_parser",               # pages in Markdown
    "sphinx.ext.autodoc",        # reference taken from the docstrings
    "sphinx.ext.viewcode",
    "sphinx_copybutton",
]
myst_enable_extensions = ["colon_fence", "deflist"]
myst_heading_anchors = 3
exclude_patterns = ["_build", "pt"]

autodoc_member_order = "bysource"
autodoc_typehints = "description"
copybutton_prompt_text = "$ "
copybutton_only_copy_prompt_lines = True

html_theme = "furo"
html_title = "Persona Evidence"
html_logo = "_static/logo.svg"
html_show_sphinx = False
templates_path = ["_templates"]
html_context = {
    "author": author,
    "website": "https://emanuelelias.eng.br/",
    "linkedin": "https://www.linkedin.com/in/emanuel-elias/",
}
html_sidebars = {"**": [
    "sidebar/brand.html", "sidebar/search.html", "sidebar/scroll-start.html",
    "sidebar/navigation.html", "sidebar/scroll-end.html", "sidebar/author.html",
]}
html_static_path = ["_static"]
html_css_files = ["custom.css"]
html_theme_options = {
    "light_css_variables": {"color-brand-primary": "#1446a0", "color-brand-content": "#1446a0"},
    "dark_css_variables": {"color-brand-primary": "#9cc3ff", "color-brand-content": "#9cc3ff"},
}


def add_language_button(app, pagename, templatename, context, doctree):
    """Links each page to the same page in the other language."""
    if "body" not in context:
        return
    up = "../" * pagename.count("/")
    target = f"{up}../{pagename}.html" if portuguese else f"{up}pt/{pagename}.html"
    label, code = ("Read in English", "en") if portuguese else ("Ler em português", "pt-BR")
    context["body"] = (f'<a class="language-button" href="{target}" lang="{code}" '
                       f'hreflang="{code}">{label}</a>' + context["body"])


def setup(app):
    app.connect("html-page-context", add_language_button)
