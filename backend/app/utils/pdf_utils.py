from reportlab.pdfgen import canvas

class NumeracaoCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_number(self, page_count):
        self.setFont("Helvetica", 9)
        texto = f"Página {self._pageNumber} de {page_count}"
        self.drawRightString(self._pagesize[0] - 30, 15, texto)

def criar_desenhar_cabecalho(cliente, projeto, data_hora):
    def desenhar_cabecalho(canvas, doc):
        canvas.saveState()
        canvas.setFont('Helvetica-Bold', 16)
        canvas.drawCentredString(doc.pagesize[0] / 2.0, doc.pagesize[1] - 35, "Lista de Compras")
        
        canvas.setFont('Helvetica-Bold', 10)
        canvas.drawString(doc.leftMargin, doc.pagesize[1] - 60, "Cliente:")
        
        canvas.setFont('Helvetica', 10)
        canvas.drawString(doc.leftMargin + 45, doc.pagesize[1] - 60, cliente)
        
        canvas.setFont('Helvetica-Bold', 10)
        canvas.drawRightString(doc.pagesize[0] - doc.rightMargin - 120, doc.pagesize[1] - 60, "Data/Hora:")
        
        canvas.setFont('Helvetica', 10)
        canvas.drawRightString(doc.pagesize[0] - doc.rightMargin, doc.pagesize[1] - 60, data_hora)
        
        canvas.setFont('Helvetica-Bold', 10)
        canvas.drawString(doc.leftMargin, doc.pagesize[1] - 75, "Projeto:")
        
        canvas.setFont('Helvetica', 10)
        canvas.drawString(doc.leftMargin + 45, doc.pagesize[1] - 75, projeto)
        
        canvas.line(doc.leftMargin, doc.pagesize[1] - 85, doc.pagesize[0] - doc.rightMargin, doc.pagesize[1] - 85)
        canvas.restoreState()
    
    return desenhar_cabecalho