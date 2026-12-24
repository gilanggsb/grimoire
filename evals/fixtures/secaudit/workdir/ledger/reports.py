import os
import subprocess

from . import config


def render_pdf(invoice_id):
    source = os.path.join(config.REPORT_DIR, f"invoice-{invoice_id}.html")
    target = os.path.join(config.REPORT_DIR, f"invoice-{invoice_id}.pdf")
    subprocess.run(["wkhtmltopdf", "--quiet", source, target], check=True)
    return target
