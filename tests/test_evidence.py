import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from evidence import check_claims


class EvidenceTests(unittest.TestCase):
    def validate(self, report, statement, quote):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"step-02.stdout").write_text("case rate = 12.3456%\n")
            check_claims({"report":report,"claims":[{"statement":statement,"output":"step-02.stdout",
                          "evidence_line":quote}]},root)

    def test_rounding_and_filenames(self):
        self.validate("Rate 12.35% (step-02.py).","Rate 12.35%","case rate = 12.3456%")

    def test_wrong_unit_wrong_value_made_up_quote_and_unregistered_number(self):
        for report,statement,line in [
            ("Rate 12.35","Rate 12.35","case rate = 12.3456%"),
            ("Rate 13%","Rate 13%","case rate = 12.3456%"),
            ("Rate 12.35%","Rate 12.35%","case rate = 12.35%"),
            ("Rate 12.35% for 8 records","Rate 12.35%","case rate = 12.3456%"),
        ]:
            with self.subTest(report=report,line=line), self.assertRaises(ValueError):
                self.validate(report,statement,line)

    def test_colon_and_label_only_statement(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"step-02.stdout").write_text("case rate: 0.3750\n")
            check_claims({"report":"Rate 0.3750","claims":[
                {"statement":"case rate","output":"step-02.stdout",
                 "evidence_line":"case rate: 0.3750"}]},root)

    def test_exact_multiline_output_supported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"step-02.stdout").write_text("Rows in visits.csv:\n8\n")
            check_claims({"report":"There are 8 records","claims":[
                {"statement":"8 records","output":"step-02.stdout",
                 "evidence_line":"Rows in visits.csv:\n8"}]},root)

    def test_list_numbers_are_not_research_quantities(self):
        self.validate("Rate 12.35%.\n1. A limitation\n2. Another limitation",
                      "Rate 12.35%", "case rate = 12.3456%")

    def test_qualitative_report_allowed_after_schema_inspection(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)
            (path/'step-01.stdout').write_text('Columns: order_id, duration_minutes\n')
            check_claims({'report':'Satisfaction is unavailable in this view', 'claims':[
                {'statement':'Satisfaction is unavailable in this view','output':'step-01.stdout','evidence_line':''}]},path)


class CitationTests(unittest.TestCase):
    def test_existing_files_do_not_make_a_mismatched_pair_valid(self):
        from evidence import validate_claim_references
        pairs={('step-01.py','step-01.stdout'),('step-02.py','step-02.stdout')}
        claim={'statement':'Synthetic measurement','script':'step-01.py','output':'step-02.stdout'}
        with self.assertRaisesRegex(ValueError,'exact available'):
            validate_claim_references([claim],pairs)
        claim['output']='step-01.stdout'
        validate_claim_references([claim],pairs)
