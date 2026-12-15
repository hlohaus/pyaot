import csv
import io

rows = list(csv.reader(io.StringIO(
    'a,b,c\r\n"x,y","q""z",\r\n\nlast,2,3\n')))
print(rows)

print(list(csv.reader(['a, b, "c"'], skipinitialspace=True)))
print(list(csv.reader(['"x\ny",2\n', '3,4\n'])))
print(list(csv.reader(['1,"2",,4'],
                      quoting=csv.QUOTE_NONNUMERIC)))
print(list(csv.reader(['a;b;c'], delimiter=';')))
print(list(csv.reader(['a\\,b,c'], escapechar='\\',
                      quoting=csv.QUOTE_NONE)))

out = io.StringIO()
writer = csv.writer(out)
writer.writerow(['a,b', 'c"d', '', None, 1, 1.5, True, 'x\ny'])
writer.writerow(['only'])
writer.writerow([])
print(repr(out.getvalue()))

for quoting in (csv.QUOTE_ALL, csv.QUOTE_NONNUMERIC):
    out = io.StringIO()
    csv.writer(out, quoting=quoting).writerow(['a', 1, None])
    print(repr(out.getvalue()))

out = io.StringIO()
csv.writer(out, dialect='unix').writerow(['a', 1])
print(repr(out.getvalue()))

out = io.StringIO()
csv.writer(out, delimiter='\t',
           lineterminator='\n').writerows([['a', 'b'], ['c']])
print(repr(out.getvalue()))

reader = csv.DictReader(io.StringIO('name,age\nalice,30\nbob\n'))
print(reader.fieldnames)
print(list(reader))
print(list(csv.DictReader(['a,b', '1', '2,3,4'],
                          restkey='x', restval='-')))

out = io.StringIO()
dict_writer = csv.DictWriter(out, fieldnames=['name', 'age'],
                             lineterminator='\n')
dict_writer.writeheader()
dict_writer.writerow({'name': 'alice', 'age': 30})
dict_writer.writerow({'name': 'bob'})
print(repr(out.getvalue()))
try:
    dict_writer.writerow({'name': 'x', 'extra': 1})
except ValueError as exc:
    print("ValueError", 'extra' in str(exc))

csv.register_dialect('pipe', delimiter='|',
                     quoting=csv.QUOTE_ALL)
print(sorted(csv.list_dialects()))
print(csv.get_dialect('pipe').delimiter)
out = io.StringIO()
csv.writer(out, dialect='pipe', lineterminator='\n').writerow(
    ['a', 'b'])
print(repr(out.getvalue()))
csv.unregister_dialect('pipe')
print('pipe' in csv.list_dialects())

print(csv.Sniffer().sniff('a;b;c\n1;2;3\n').delimiter)
print(csv.Sniffer().has_header('name,age\nalice,30\nbob,25\n'))
print(csv.field_size_limit())
print(csv.field_size_limit(1000), csv.field_size_limit())
csv.field_size_limit(131072)
