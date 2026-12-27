"""REPORT.md = memo.md + generated tables."""
def read(p): return open(p).read()
def down(t): return "\n".join("#" + l if l.startswith("#") else l for l in t.splitlines())
parts = [read("memo.md"), "---\n\n" + down(read("outputs/data_quality.md")),
    "## Unit economics\n\nStore cost is spread over each store-week's night orders. The headline margin follows the cost sheet, which does not mention refunds; the last column also deducts refunded value in full.\n\n### By hour band\n\n" + read("outputs/economics_by_band.md")
    + "\n\n### By city\n\n" + read("outputs/economics_by_city.md"),
    down(read("outputs/scenario.md")),
    down(read("outputs/answers.md")), down(read("outputs/experiment.md")).replace("(novelty.png)", "(outputs/novelty.png)"),
    read("notes.md")]
open("REPORT.md", "w").write("\n\n".join(parts) + "\n")
