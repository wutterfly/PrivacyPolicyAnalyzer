from collections import defaultdict
from io import BytesIO

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

from privacy_policy_analyzer.analysis.structure import StructuredEntry
from privacy_policy_analyzer.shared.logging import get_logger

logger = get_logger(__name__)

TOPIC_COLOR_MAP = {
    "Audience": "#e41a1c",
    "Contact": "#377eb8",
    "Control": "#4daf4a",
    "Deletion": "#984ea3",
    "LegalBasis": "#ff7f00",
    "Policy": "#a65628",
    "Processing": "#f781bf",
    "Purpose": "#00CED1",
    "Retention": "#32CD32",
    "Selling": "#FF1493",
    "Sharing": "#FF8C00",
    "ThirdParty": "#8B008B",
    "UserRights": "#00FF7F",
    "Security/Privacy": "#DC143C",
}


def generate_topic_map(data: list[StructuredEntry], dpi: int = 300) -> bytes:
    """Generate a topic map visualization from structured entries."""

    data = [item for item in data if item.text.strip()]

    topic_counts = defaultdict(int)
    for item in data:
        for topic in item.topics:
            if topic.topic != "Other":
                topic_counts[topic.topic] += 1

    significant_topics = {topic for topic, count in topic_counts.items() if count >= 5}
    all_topics = sorted(list(significant_topics))

    topic_colors = {}
    fallback_colors = ["#999999", "#666666", "#CCCCCC", "#555555"]
    fallback_idx = 0

    for topic in all_topics:
        if topic in TOPIC_COLOR_MAP:
            topic_colors[topic] = TOPIC_COLOR_MAP[topic]
        else:
            topic_colors[topic] = fallback_colors[fallback_idx % len(fallback_colors)]
            fallback_idx += 1
            logger.warning("Unknown topic using fallback color: topic=%s", topic)

    fig, ax = plt.subplots(figsize=(8, 12))

    chunk_size = 5
    chunks = []
    for i in range(0, len(data), chunk_size):
        chunk = data[i : i + chunk_size]
        chunk_topics = defaultdict(int)
        for item in chunk:
            item_topics = [
                t.topic for t in item.topics if t.topic in significant_topics
            ]
            for topic in item_topics:
                chunk_topics[topic] += 1
        chunks.append(chunk_topics)

    y_position = len(chunks)
    bar_height = 1

    for chunk_topics in chunks:
        if chunk_topics:
            total = sum(chunk_topics.values())
            x_offset = 0
            for topic in all_topics:
                count = chunk_topics.get(topic, 0)
                if count > 0:
                    width = count / total
                    color = topic_colors[topic]
                    ax.barh(
                        y_position,
                        width,
                        left=x_offset,
                        height=bar_height,
                        color=color,
                        edgecolor="white",
                        linewidth=0.5,
                    )
                    x_offset += width
        else:
            ax.barh(
                y_position,
                1.0,
                height=bar_height,
                color="#f0f0f0",
                edgecolor="white",
                linewidth=0.5,
            )

        y_position -= bar_height

    legend_patches = [
        mpatches.Patch(
            color=topic_colors[topic], label=f"{topic} ({topic_counts[topic]})"
        )
        for topic in all_topics
    ]
    ax.legend(
        handles=legend_patches,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.05),
        fontsize=9,
        frameon=True,
        ncol=4,
        title="Topics (count)",
        title_fontsize=10,
    )

    ax.set_xlim(0, 1)
    ax.set_ylim(0, len(chunks))
    ax.set_xlabel("Topic Distribution", fontsize=12, fontweight="bold")
    ax.set_ylabel("Position in Policy", fontsize=12, fontweight="bold")
    ax.set_title(
        f"Privacy Policy Topic Distribution\n(Each bar = ~({chunk_size}) items)",
        fontsize=14,
        fontweight="bold",
        pad=15,
    )
    ax.set_xticks([])

    positions = [
        0,
        len(chunks) // 4,
        len(chunks) // 2,
        3 * len(chunks) // 4,
        len(chunks),
    ]
    labels = ["End", "75%", "50%", "25%", "Start"]
    ax.set_yticks(positions)
    ax.set_yticklabels(labels, fontsize=10)

    ax.grid(axis="y", alpha=0.2, linestyle="--")

    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight")
    buf.seek(0)

    plt.close(fig)

    return buf.getvalue()


SCOPE_COLOR_MAP = {
    "Website": "#1f77b4",
    "App": "#ff7f0e",
    "Device": "#2ca02c",
    "Store": "#d62728",
    "BackendService": "#9467bd",
    "Recruitment": "#8c564b",
    "Communication": "#e377c2",
    "Account": "#7f7f7f",
    "Services": "#bcbd22",
    "Event/Program": "#17becf",
    "Unspecified": "#aec7e8",
}


def generate_scope_map(data: list[StructuredEntry], dpi: int = 300) -> bytes:
    """Generate a scope map visualization from structured entries."""

    data = [item for item in data if item.text.strip()]

    scope_counts = defaultdict(int)
    for item in data:
        for scope in item.scopes:
            if scope != "Unspecified":
                scope_counts[scope] += 1

    significant_scopes = {
        scope for scope, count in scope_counts.items() if count >= 5
    }
    all_scopes = sorted(list(significant_scopes))

    scope_colors = {}
    fallback_colors = ["#999999", "#666666", "#CCCCCC", "#555555"]
    fallback_idx = 0

    for scope in all_scopes:
        if scope in SCOPE_COLOR_MAP:
            scope_colors[scope] = SCOPE_COLOR_MAP[scope]
        else:
            scope_colors[scope] = fallback_colors[
                fallback_idx % len(fallback_colors)
            ]
            fallback_idx += 1
            logger.warning("Unknown scope using fallback color: scope=%s", scope)

    fig, ax = plt.subplots(figsize=(8, 12))

    chunk_size = 5
    chunks = []
    for i in range(0, len(data), chunk_size):
        chunk = data[i : i + chunk_size]
        chunk_scopes = defaultdict(int)
        for item in chunk:
            item_scopes = [c for c in item.scopes if c in significant_scopes]
            for scope in item_scopes:
                chunk_scopes[scope] += 1
        chunks.append(chunk_scopes)

    y_position = len(chunks)
    bar_height = 1

    for chunk_scopes in chunks:
        if chunk_scopes:
            total = sum(chunk_scopes.values())
            x_offset = 0
            for scope in all_scopes:
                count = chunk_scopes.get(scope, 0)
                if count > 0:
                    width = count / total
                    color = scope_colors[scope]
                    ax.barh(
                        y_position,
                        width,
                        left=x_offset,
                        height=bar_height,
                        color=color,
                        edgecolor="white",
                        linewidth=0.5,
                    )
                    x_offset += width
        else:
            ax.barh(
                y_position,
                1.0,
                height=bar_height,
                color="#f0f0f0",
                edgecolor="white",
                linewidth=0.5,
            )

        y_position -= bar_height

    legend_patches = [
        mpatches.Patch(
            color=scope_colors[scope],
            label=f"{scope} ({scope_counts[scope]})",
        )
        for scope in all_scopes
    ]
    ax.legend(
        handles=legend_patches,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.05),
        fontsize=9,
        frameon=True,
        ncol=4,
        title="Scopes (count)",
        title_fontsize=10,
    )

    ax.set_xlim(0, 1)
    ax.set_ylim(0, len(chunks))
    ax.set_xlabel("Scope Distribution", fontsize=12, fontweight="bold")
    ax.set_ylabel("Position in Policy", fontsize=12, fontweight="bold")
    ax.set_title(
        f"Privacy Policy Scope Distribution\n(Each bar = ~({chunk_size}) items)",
        fontsize=14,
        fontweight="bold",
        pad=15,
    )
    ax.set_xticks([])

    positions = [
        0,
        len(chunks) // 4,
        len(chunks) // 2,
        3 * len(chunks) // 4,
        len(chunks),
    ]
    labels = ["End", "75%", "50%", "25%", "Start"]
    ax.set_yticks(positions)
    ax.set_yticklabels(labels, fontsize=10)

    ax.grid(axis="y", alpha=0.2, linestyle="--")

    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight")
    buf.seek(0)

    plt.close(fig)

    return buf.getvalue()
