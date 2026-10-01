def parse_results(lines):
    results = {}
    for line in lines:
        if ':' in line:
            filename, status = line.strip().split(':')
            results[filename.strip()] = status.strip()
    return results

def compare_results(log1, log2):
    results1 = parse_results(log1.strip().split('\n'))
    results2 = parse_results(log2.strip().split('\n'))

    all_files = sorted(set(results1.keys()) | set(results2.keys()))
    mismatches = []

    for filename in all_files:
        status1 = results1.get(filename)
        status2 = results2.get(filename)
        if status1 != status2:
            mismatches.append((filename, status1, status2))

    if mismatches:
        print("Differences found:")
        for filename, status1, status2 in mismatches:
            print(f"{filename}: File 1 = {status1}, File 2 = {status2}")
    else:
        print("No differences found. All test results match.")



# Example usage:
log1 = """
testfiles/testi.pas: Fail
testfiles/testw.pas: Fail
testfiles/testj.pas: Fail
testfiles/teste.pas: Fail
testfiles/tests.pas: Fail
testfiles/testg.pas: Fail
testfiles/testd.pas: Fail
testfiles/testk.pas: Fail
testfiles/testn.pas: Fail
testfiles/testo.pas: Fail
testfiles/testr.pas: Fail
testfiles/testy.pas: Fail
testfiles/testp.pas: Fail
testfiles/testu.pas: Fail
testfiles/testz.pas: Fail
testfiles/testq.pas: Fail
testfiles/testt.pas: Fail
testfiles/testh.pas: Fail
testfiles/testm.pas: Fail
testfiles/testc.pas: Fail
testfiles/testl.pas: Fail
testfiles/testx.pas: Fail
testfiles/testv.pas: Fail
testfiles/testf.pas: Fail
testfiles/testa.pas: Fail
testfiles/testb.pas: Fail
testfiles/testok3.pas: Successful
testfiles/testok2.pas: Successful
testfiles/testok5.pas: Successful
testfiles/testok6.pas: Successful
testfiles/testok7.pas: Successful
testfiles/testok1.pas: Successful
testfiles/testok4.pas: Successful
testfiles/fun3.pas: Fail
testfiles/fun5.pas: Successful
testfiles/fun1.pas: Fail
testfiles/fun2.pas: Fail
testfiles/fun4.pas: Successful
testfiles/sem4.pas: Successful
testfiles/sem1.pas: Fail
testfiles/sem2.pas: Fail
testfiles/sem3.pas: Fail
testfiles/sem5.pas: Successful
"""


log2 = """
testfiles/testa.pas: Fail
testfiles/testb.pas: Fail
testfiles/testc.pas: Fail
testfiles/testd.pas: Fail
testfiles/teste.pas: Fail
testfiles/testf.pas: Fail
testfiles/testg.pas: Fail
testfiles/testh.pas: Fail
testfiles/testi.pas: Fail
testfiles/testj.pas: Fail
testfiles/testk.pas: Fail
testfiles/testl.pas: Fail
testfiles/testm.pas: Fail
testfiles/testn.pas: Fail
testfiles/testo.pas: Fail
testfiles/testp.pas: Fail
testfiles/testq.pas: Fail
testfiles/testr.pas: Fail
testfiles/tests.pas: Fail
testfiles/testt.pas: Fail
testfiles/testu.pas: Fail
testfiles/testv.pas: Fail
testfiles/testw.pas: Fail
testfiles/testx.pas: Fail
testfiles/testy.pas: Fail
testfiles/testz.pas: Fail
testfiles/testok1.pas: Successful
testfiles/testok2.pas: Successful
testfiles/testok3.pas: Successful
testfiles/testok4.pas: Successful
testfiles/testok5.pas: Successful
testfiles/testok6.pas: Successful
testfiles/testok7.pas: Successful
testfiles/fun1.pas: Fail
testfiles/fun2.pas: Fail
testfiles/fun3.pas: Fail
testfiles/fun4.pas: Successful
testfiles/fun5.pas: Fail
testfiles/sem1.pas: Fail
testfiles/sem2.pas: Fail
testfiles/sem3.pas: Fail
testfiles/sem4.pas: Successful
testfiles/sem5.pas: Successful
"""
if __name__ == '__main__':
    compare_results(log1, log2)
