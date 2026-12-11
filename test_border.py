import docx
from docx.oxml import parse_xml

doc = docx.Document()
section = doc.sections[0]
xml_str = '<w:pgBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:offsetFrom="page"><w:top w:val="single" w:sz="12" w:space="24" w:color="000000"/><w:left w:val="single" w:sz="12" w:space="24" w:color="000000"/><w:bottom w:val="single" w:sz="12" w:space="24" w:color="000000"/><w:right w:val="single" w:sz="12" w:space="24" w:color="000000"/></w:pgBorders>'
section._sectPr.append(parse_xml(xml_str))

footer = section.footer
p_footer = footer.paragraphs[0]
p_footer.alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.RIGHT
p_footer.text = "Page "
run = p_footer.add_run()
fldChar1 = parse_xml(r'<w:fldChar xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:fldCharType="begin"/>')
instrText = parse_xml(r'<w:instrText xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xml:space="preserve"> PAGE </w:instrText>')
fldChar2 = parse_xml(r'<w:fldChar xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:fldCharType="separate"/>')
fldChar3 = parse_xml(r'<w:fldChar xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:fldCharType="end"/>')
run._r.append(fldChar1)
run._r.append(instrText)
run._r.append(fldChar2)
run._r.append(fldChar3)

doc.add_paragraph('Testing page borders and page number in Word')
doc.save('test_border.docx')
print('Page borders and dynamic page number added successfully!')
