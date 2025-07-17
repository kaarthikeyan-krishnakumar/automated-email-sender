def render_template(template_str, recipient):
    return template_str.format(
        name=recipient.get("name", "")
    )
