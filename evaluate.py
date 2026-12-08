import json
import time
from pathlib import Path

from app.pdf_parser import extract_text
from app.invoice_extractor import extract_invoice_details

project_root = Path(__file__).resolve().parent
evaluation_dir = project_root / "evaluation"
with (evaluation_dir / "ground_truth.json").open(encoding="utf-8") as file:
    data = json.load(file)

correct_fields = 0
total_fields = 0
correct_invoices = 0
failed_invoices = 0
total_invoices = len(data)

field_stats = {}
processing_times = []

evaluation_start = time.perf_counter()

for filename, expected in data.items():
    file_path = str(project_root / "sample_invoices" / filename)

    start_time = time.perf_counter()

    invoice_text = extract_text(file_path, preserve_layout=True)
    actual = extract_invoice_details(invoice_text)

    end_time = time.perf_counter()

    processing_time = end_time - start_time
    processing_times.append(processing_time)

    print("Invoice:", filename)
    print(f"Processing Time: {processing_time:.2f} seconds")

    total_fields += len(expected)
    invoice_correct = True

    if actual is not None:
        actual_dict = actual.model_dump(mode="json")
    else:
        actual_dict = {}
        failed_invoices += 1
        invoice_correct = False
        print("Extraction Failed")

    for field, value in expected.items():

        if field not in field_stats:
            field_stats[field] = {
                "correct": 0,
                "total": 0
            }

        field_stats[field]["total"] += 1

        if (
            actual is not None
            and field in actual_dict
            and value == actual_dict[field]
        ):
            correct_fields += 1
            field_stats[field]["correct"] += 1

            print(field, "Correct")

        else:
            invoice_correct = False

            print(field, "Incorrect")
            print("Expected:", value)
            print("Actual:", actual_dict.get(field))

    if invoice_correct:
        correct_invoices += 1

    print("*" * 60)


evaluation_end = time.perf_counter()


# Accuracy metrics

field_accuracy = (
    (correct_fields / total_fields) * 100
    if total_fields else 0
)

invoice_accuracy = (
    (correct_invoices / total_invoices) * 100
    if total_invoices else 0
)


# Performance metrics

total_processing_time = sum(processing_times)

average_processing_time = (
    total_processing_time / len(processing_times)
    if processing_times else 0
)

fastest_invoice = min(processing_times, default=0)
slowest_invoice = max(processing_times, default=0)

evaluation_duration = evaluation_end - evaluation_start


# Evaluation summary

print("\nEVALUATION SUMMARY")
print("=" * 60)

print("Total Invoices:", total_invoices)
print("Correct Invoices:", correct_invoices)
print("Failed Extractions:", failed_invoices)
print("Total Fields:", total_fields)
print("Correct Fields:", correct_fields)

print(f"Field-Level Accuracy: {field_accuracy:.2f}%")
print(f"Invoice-Level Accuracy: {invoice_accuracy:.2f}%")


# Individual field accuracy

print("\nFIELD-SPECIFIC ACCURACY")

for field, stats in field_stats.items():
    accuracy = (stats["correct"] / stats["total"]) * 100

    stats["accuracy"] = round(accuracy, 2)

    print(f"{field}: {accuracy:.2f}%")


# Performance summary

print("\nPERFORMANCE METRICS")
print("=" * 60)

print(f"Total Processing Time: {total_processing_time:.2f}s")
print(f"Average Processing Time: {average_processing_time:.2f}s")
print(f"Fastest Invoice: {fastest_invoice:.2f}s")
print(f"Slowest Invoice: {slowest_invoice:.2f}s")
print(f"Evaluation Duration: {evaluation_duration:.2f}s")


# Save evaluation report

report = {
    "total_invoices": total_invoices,
    "correct_invoices": correct_invoices,
    "failed_invoices": failed_invoices,
    "total_fields": total_fields,
    "correct_fields": correct_fields,
    "field_level_accuracy": round(field_accuracy, 2),
    "invoice_level_accuracy": round(invoice_accuracy, 2),
    "field_specific_accuracy": field_stats,
    "performance_metrics": {
        "total_processing_time_seconds": round(total_processing_time, 2),
        "average_processing_time_seconds": round(average_processing_time, 2),
        "fastest_invoice_seconds": round(fastest_invoice, 2),
        "slowest_invoice_seconds": round(slowest_invoice, 2),
        "evaluation_duration_seconds": round(evaluation_duration, 2)
    }
}

output_path = evaluation_dir / "latest_results.json"
with output_path.open("w", encoding="utf-8") as file:
    json.dump(report, file, indent=4)

print(f"\nEvaluation report saved to {output_path}")
