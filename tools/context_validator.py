
import re


# ==========================================
# HARDWARE PATTERNS
# ==========================================

CPU_PATTERNS = [
    r"\bcpu\b",
    r"\bcpus\b",
    r"\bcpu.only\b",
    r"\bcpu inference\b",
    r"\bcpu execution\b",
    r"\bon cpu\b"
]

ACCELERATOR_PATTERNS = [
    r"\bgpu\b",
    r"\bgpus\b",
    r"\btpu\b",
    r"\bedge tpu\b",
    r"\bnpu\b",
    r"\bcuda\b",
    r"\btensorrt\b",
    r"\brtx\s*\d+\b",
    r"\bjetson\b",
    r"\baccelerator\b",
    r"\baccelerators\b"
]

AMBIGUOUS_DEVICE_PATTERNS = [
    r"\braspberry pi\b",
    r"\bpi\s*[345]\b",
    r"\brk3588\b",
    r"\brk3568\b",
    r"\brv1106\b",
    r"\bsoc\b"
]


# ==========================================
# PATTERN MATCHING
# ==========================================

def matches_pattern(text, patterns):

    return any(
        re.search(
            pattern,
            text,
            re.IGNORECASE
        )
        for pattern in patterns
    )


# ==========================================
# DETECT RESEARCH CONSTRAINTS
# ==========================================

def detect_constraints(topic):

    cpu_required = matches_pattern(
        topic,
        CPU_PATTERNS
    )

    accelerator_requested = matches_pattern(
        topic,
        ACCELERATOR_PATTERNS
    )

    return {
        "cpu_required": cpu_required,

        "accelerator_requested": (
            accelerator_requested
        ),

        "strict_cpu": (
            cpu_required
            and not accelerator_requested
        )
    }


# ==========================================
# VALIDATE EVIDENCE CONTEXT
# ==========================================

def validate_evidence_context(
    topic,
    evidence
):

    constraints = detect_constraints(topic)

    cpu_mentioned = matches_pattern(
        evidence,
        CPU_PATTERNS
    )

    accelerator_mentioned = matches_pattern(
        evidence,
        ACCELERATOR_PATTERNS
    )

    ambiguous_device = matches_pattern(
        evidence,
        AMBIGUOUS_DEVICE_PATTERNS
    )

    result = {
        "valid": True,
        "hardware_context": "unspecified",
        "reason": "",
        "constraints": constraints
    }

    if cpu_mentioned and accelerator_mentioned:

        result["hardware_context"] = "mixed"

    elif accelerator_mentioned:

        result["hardware_context"] = "accelerator"

    elif cpu_mentioned:

        result["hardware_context"] = "cpu_mentioned"

    elif ambiguous_device:

        result["hardware_context"] = "ambiguous_device"

    # Apply strict filtering only when
    # the research objective requires CPU.

    if constraints["strict_cpu"]:

        if accelerator_mentioned:

            result["valid"] = False

            result["reason"] = (
                "Accelerator or mixed hardware "
                "context detected"
            )

        elif not cpu_mentioned:

            result["valid"] = False

            result["reason"] = (
                "CPU execution context "
                "not explicitly identified"
            )

    return result


# ==========================================
# STANDALONE TEST
# ==========================================

if __name__ == "__main__":

    topic = (
        "Best lightweight object detection "
        "models for CPU inference"
    )

    samples = [

        "YOLOv8 Nano achieved 16 ms inference "
        "latency on Jetson Orin Nano.",

        "SSD MobileNet achieved 10 ms "
        "inference latency using Edge TPU.",

        "YOLOv8 Nano achieved 45 ms "
        "inference latency on CPU.",

        "SSD MobileNet achieved 93 ms "
        "inference latency on Raspberry Pi 5.",

        "ONNX Runtime reduced CPU inference "
        "latency by 25%.",

        "YOLOv8 achieved an inference "
        "latency of 30 ms.",

        "GPU inference was faster than "
        "CPU inference."

    ]

    print("=" * 60)
    print("EVIDENCE CONTEXT VALIDATION")
    print("=" * 60)

    print("Research topic:", topic)

    for index, evidence in enumerate(
        samples,
        start=1
    ):

        result = validate_evidence_context(
            topic,
            evidence
        )

        print(f"\nTest {index}")

        print("Evidence:", evidence)

        print(
            "Hardware context:",
            result["hardware_context"]
        )

        print(
            "Accepted:",
            result["valid"]
        )

        if result["reason"]:

            print(
                "Reason:",
                result["reason"]
            )

        print("-" * 60)
