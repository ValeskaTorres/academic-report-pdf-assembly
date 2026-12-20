# Montagem de Relatório Acadêmico em PDF Único (ABNT)

**Português** · [English](README.en.md)

Organizar um relatório acadêmico pela ABNT e juntar relatório e anexos em um único PDF,
com separadores, marcadores (bookmarks) e tamanho controlado, pronto para enviar por e-mail.

> **Nenhum documento real está neste repositório.** Relatório, anexos e imagens de exemplo são
> gerados pelo script `src/make_samples.py`, com textos fictícios.

![Páginas do PDF montado: capa, introdução, anexos e página A INCLUIR](docs/preview.png)

## Problema

Um relatório final de pós-doutorado precisava ser entregue ao supervisor, mas não existia modelo
próprio para esse tipo de documento, e o material estava espalhado: texto no Google Docs, fotos,
cartazes, certificados, apresentação e catálogo em arquivos e e-mails diferentes. Mandar tudo
separado gera confusão de versões; juntar à mão é lento e o arquivo final fica pesado demais.

## Material

- Relatório fictício com elementos ABNT (capa, folha de rosto, resumo, sumário, seções, referências)
- Anexos fictícios: fotos pesadas, cartaz, programação, certificado e catálogo
- `annexes.yaml`: ordem, título e arquivos de cada anexo (aceita PDF, imagens e .pptx/.docx)

```
annexes.yaml            # o que entra e em que ordem
src/make_samples.py     # gera os exemplos fictícios
src/assemble.py         # monta as versões completa e leve
src/check.py            # confere páginas, marcadores, avisos e gera miniaturas
docs/checklist-abnt.md  # lista de conferência das normas
```

## Ferramentas

Python (pypdf, reportlab, Pillow) · qpdf · poppler (pdftotext, pdftoppm) · LibreOffice ·
Google Docs e Drive (via conectores do Claude) · normas ABNT

## Método

1. **Estrutura ABNT**: escolha da NBR 10719 (relatório técnico e/ou científico) como base, por não
   haver norma específica para relatório de pós-doutorado, complementada pelas NBR 14724, 10520,
   6023, 6024, 6027 e 6028. Checklist em `docs/checklist-abnt.md`.
2. **Revisão do documento**: paginação a partir da introdução, sumário único, conferência de
   citações e referências na fonte original.
3. **Conversão**: imagens e apresentação viram PDF (Pillow e LibreOffice).
4. **Montagem**: uma página separadora para cada anexo (reportlab) e páginas-aviso "A INCLUIR"
   para o que ainda falta.
5. **Marcadores**: um bookmark por anexo, para navegar pelo PDF.
6. **Compressão**: redução das imagens para o arquivo caber no envio.
7. **Duas versões**: leve (sem o catálogo) e completa.
8. **Conferência**: miniaturas das páginas (pdftoppm) e extração de texto (pdftotext).

## Resultados

- Um único PDF com relatório e anexos, navegável por marcadores.
- Versão leve com 94 páginas (~19 MB) e versão completa com 144 páginas (~38 MB).
- Referências conferidas na fonte e sumário coerente com a numeração impressa.
- Na demonstração deste repositório: 8 arquivos de entrada com 39,7 MB viram um PDF de 32 páginas
  com 0,9 MB, com marcadores por anexo e uma página "A INCLUIR" para o arquivo que falta.

## Como rodar

Precisa de Python 3.10+. Para converter .pptx/.docx, instale o LibreOffice; para as miniaturas,
o poppler-utils.

```bash
pip install -r requirements.txt
bash run_demo.sh   # gera os exemplos e monta output/relatorio_completo.pdf e output/relatorio_leve.pdf
```

## O que aprendi

_(a escrever)_

## Licença

MIT
