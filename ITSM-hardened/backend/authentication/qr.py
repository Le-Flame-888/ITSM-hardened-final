import base64
from reportlab.graphics.barcode.qr import QrCodeWidget


def provisioning_qr_data_url(uri):
    """Encode locally; SVG contains only geometry, never the URI as text/metadata."""
    qr = QrCodeWidget(uri, barLevel='M').qr
    qr.make()
    quiet_zone = 4
    size = qr.getModuleCount() + 2 * quiet_zone
    path = ' '.join(f'M{x + quiet_zone},{y + quiet_zone}h1v1h-1z'
                    for y, row in enumerate(qr.modules) for x, dark in enumerate(row) if dark)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" shape-rendering="crispEdges">'
           f'<rect width="{size}" height="{size}" fill="white"/><path d="{path}" fill="black"/></svg>')
    return 'data:image/svg+xml;base64,' + base64.b64encode(svg.encode('utf-8')).decode('ascii')
