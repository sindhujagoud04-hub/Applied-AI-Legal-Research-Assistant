
import json
from pathlib import Path
from collections import Counter

ROOT = Path(".")
REVIEW_FILE = ROOT / "outputs/client_a_review.json"
TRANSCRIPT_FILE = ROOT / "data/meetings/client_a_meeting.txt"
OUTPUT_FILE = ROOT / "outputs/client_a_minutes.md"

with open(REVIEW_FILE, "r", encoding="utf-8") as file:
    spans = json.load(file)

transcript = TRANSCRIPT_FILE.read_text(encoding="utf-8")

if len(spans) != 45:
    raise ValueError("Expected 45 Client A spans.")

if any(item["reviewed_role"] is None for item in spans):
    raise ValueError("Some spans have not been reviewed.")

# Verify every span against its original transcript offsets.
for item in spans:
    original = transcript[
        item["offset_start"]:item["offset_end"]
    ]

    if original != item["text"]:
        raise ValueError(
            f"Source mismatch for {item['span_id']}"
        )

def source(*span_ids):
    return ", ".join(span_ids)

role_counts = Counter(
    item["reviewed_role"] for item in spans
)

lines = [
    "# Client A – Meeting Minutes",
    "",
    "**Matter:** Aster Components – Invoice INV-2026-017",
    "**Meeting date:** 7 April 2026",
    "**Participants:** Nisha (lawyer), Arjun (researcher), "
    "Meera (client representative)",
    "**Source:** Synthetic assessment transcript, "
    "`data/meetings/client_a_meeting.txt`",
    "",
    "> These minutes are based on the supplied synthetic transcript. "
    "They record statements and decisions made during the meeting; "
    "they do not establish disputed facts or legal findings.",
    "",
    "## 1. Purpose",
    "",
    "The meeting was held to organise the evidence and work on the "
    "payment dispute, not to determine which party's account is true. "
    f"Source: {source('S001', 'S002')}.",
    "",
    "## 2. Payment dispute and documents",
    "",
    "- The petition states that INR 80,000 was received.",
    "- The original reply states that INR 480,000 was paid.",
    "- Meera stated that the invoice total was INR 480,000.",
    "- The meeting identified no court finding resolving the payment "
    "difference in the materials discussed.",
    "- The original reply states 28 March 2026; the corrected reply "
    "states 30 March 2026. These are statements in different copies "
    "of one response, not independent confirmation of a bank transfer.",
    "",
    "Sources: S003–S005, S009–S011.",
    "",
    "## 3. Decisions",
    "",
    "1. Use the corrected reply as the current response for the working "
    "comparison and retain the original reply to trace older citations. "
    "Keep the two dates clearly attributed to their respective copies. "
    "This does not establish that a transfer occurred on either date. "
    "Source: S013–S016.",
    "",
    "2. The research note must include both material supporting and "
    "limiting a further payment claim, where the supplied sources "
    "support those descriptions. Source: S025.",
    "",
    "3. No demand letter is authorised for dispatch by this meeting. "
    "Any draft is to remain for review until the evidence gaps have "
    "been considered. Meera's suggestion to send a letter tomorrow "
    "was not an approved action. Sources: S036–S041.",
    "",
    "## 4. Action items",
    "",
    "| Action | Owner | Deadline | Source |",
    "|---|---|---|---|",
    "| Collect bank statement entries and payment advice for the invoice; "
    "send them to Nisha. Report if no payment reference can be located. "
    "| Meera | 10 April 2026 | S017–S020 |",
    "| Prepare a short balanced research note, link legal statements to "
    "the passages used, and mark unanswered questions. Distinguish court "
    "findings from allegations or examples quoted in judgments. "
    "| Arjun | 11 April 2026 | S026–S032 |",
    "| Request a readable copy of the signed no-dues certificate. "
    "| Unassigned | Not agreed | S033–S035 |",
    "| Update the comparison table and list remaining evidence gaps "
    "after the bank material arrives. "
    "| Arjun | Not agreed | S043–S044 |",
    "",
    "## 5. Open issues and evidence gaps",
    "",
    "- The bank statement entries and payment advice have not yet been "
    "checked by Meera. The payment discrepancy remains unresolved. "
    "Sources: S006, S017–S020.",
    "- At the meeting, Meera did not know whether the readable "
    "no-dues certificate would arrive in time. The timing remains "
    "uncertain. Source: S038.",
    "- The petition alleges that the no-dues certificate was signed "
    "under pressure; the reply describes it as voluntary. The meeting "
    "requires balanced research. Source: S021–S025.",
    "- A readable signed copy of the no-dues certificate is still "
    "required. The owner and deadline for requesting it remain "
    "unassigned. Sources: S033–S035.",
    "- The petition's payment date is missing. Do not infer it from "
    "the reply. Keep the reply's date in its own column. Source: S045.",
    "- The demand-letter proposal remains unapproved. The supporting "
    "bank documents and certificate copy are outstanding. "
    "Sources: S036–S041.",
    "",
    "## 6. Research limitations",
    "",
    "The research note must describe the stored sources and must not "
    "claim that every later legal development has been checked. "
    "Source: S032.",
    "",
    "## 7. Role-review record",
    "",
    "The role labels in `outputs/client_a_review.json` are proposed "
    "review labels stored separately from the model predictions. "
    "They must be validated before being described as independently "
    "human-annotated ground truth.",
    "",
    "Reviewed-role counts:",
    ""
]

for role, count in sorted(role_counts.items()):
    lines.append(f"- {role}: {count}")

lines += [
    "",
    "The original model predictions remain available in the same "
    "review file under `predicted_role`.",
    ""
]

OUTPUT_FILE.parent.mkdir(exist_ok=True)
OUTPUT_FILE.write_text("\n".join(lines), encoding="utf-8")

print("Client A minutes generated.")
print("Source spans verified:", len(spans))
print("Output:", OUTPUT_FILE)
