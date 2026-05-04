nametags.pdf: nametags.tex nametags.csv
	pdflatex -interaction=nonstopmode nametags.tex

clean:
	rm -f nametags.aux nametags.log nametags.out

.PHONY: clean
