"""
Chart generation utilities using Matplotlib.
"""

import io
import base64
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import numpy as np

# Colorful predefined palette
COLORS = [
    '#FF6384',  # Red/Pink
    '#36A2EB',  # Blue
    '#FFCE56',  # Yellow
    '#4BC0C0',  # Teal
    '#9966FF',  # Purple
    '#FF9F40',  # Orange
    '#7CFC00',  # Lawn Green
    '#FF69B4',  # Hot Pink
    '#00CED1',  # Dark Turquoise
    '#FFD700',  # Gold
]


def get_colors(n):
    """Get n colors from the palette, cycling if needed."""
    return [COLORS[i % len(COLORS)] for i in range(n)]


def generate_chart(chart_type, data_points, title='', x_label='', y_label='', legend_label=''):
    """
    Generate a chart and return as base64 encoded PNG.

    Args:
        chart_type: 'line', 'bar', 'pie', 'scatter', 'area', 'horizontal_bar'
        data_points: List of {'x': value, 'y': value, 'label': optional}
        title: Chart title
        x_label: X-axis label
        y_label: Y-axis label
        legend_label: Legend label for the data series

    Returns:
        Base64 encoded PNG image string
    """
    # Extract data
    x_values = []
    y_values = []
    labels = []

    for i, point in enumerate(data_points):
        x_val = point.get('x', '')
        y_val = point.get('y', 0)
        label = point.get('label', str(x_val) if x_val else f'Item {i+1}')

        x_values.append(x_val)
        try:
            y_values.append(float(y_val))
        except (ValueError, TypeError):
            y_values.append(0)
        labels.append(label)

    if not y_values:
        return None

    # Create figure with high DPI for quality
    fig, ax = plt.subplots(figsize=(10, 6), dpi=150)

    # Set style
    plt.style.use('seaborn-v0_8-whitegrid')
    fig.patch.set_facecolor('white')
    ax.set_facecolor('#fafafa')

    colors = get_colors(len(y_values))

    if chart_type == 'line':
        # For line charts, try to use numeric x values if possible
        try:
            x_numeric = [float(x) for x in x_values]
            ax.plot(x_numeric, y_values, marker='o', linewidth=2.5, markersize=8,
                   color=COLORS[0], label=legend_label or 'Data')
        except (ValueError, TypeError):
            ax.plot(range(len(y_values)), y_values, marker='o', linewidth=2.5, markersize=8,
                   color=COLORS[0], label=legend_label or 'Data')
            ax.set_xticks(range(len(y_values)))
            ax.set_xticklabels(labels, rotation=45, ha='right')

        # Add data labels
        for i, (x, y) in enumerate(zip(range(len(y_values)), y_values)):
            ax.annotate(f'{y:.1f}', (x, y), textcoords="offset points",
                       xytext=(0, 10), ha='center', fontsize=9, fontweight='bold')

    elif chart_type == 'bar':
        bars = ax.bar(range(len(y_values)), y_values, color=colors, edgecolor='white', linewidth=1.5)
        ax.set_xticks(range(len(y_values)))
        ax.set_xticklabels(labels, rotation=45, ha='right')

        # Add data labels on bars
        for bar, val in zip(bars, y_values):
            height = bar.get_height()
            ax.annotate(f'{val:.1f}',
                       xy=(bar.get_x() + bar.get_width() / 2, height),
                       xytext=(0, 3), textcoords="offset points",
                       ha='center', va='bottom', fontsize=10, fontweight='bold')

    elif chart_type == 'horizontal_bar':
        bars = ax.barh(range(len(y_values)), y_values, color=colors, edgecolor='white', linewidth=1.5)
        ax.set_yticks(range(len(y_values)))
        ax.set_yticklabels(labels)

        # Add data labels
        for bar, val in zip(bars, y_values):
            width = bar.get_width()
            ax.annotate(f'{val:.1f}',
                       xy=(width, bar.get_y() + bar.get_height() / 2),
                       xytext=(3, 0), textcoords="offset points",
                       ha='left', va='center', fontsize=10, fontweight='bold')

    elif chart_type == 'pie':
        # Filter out zero or negative values for pie chart
        pie_data = [(l, v, c) for l, v, c in zip(labels, y_values, colors) if v > 0]
        if pie_data:
            pie_labels, pie_values, pie_colors = zip(*pie_data)
            wedges, texts, autotexts = ax.pie(
                pie_values,
                labels=pie_labels,
                colors=pie_colors,
                autopct='%1.1f%%',
                startangle=90,
                explode=[0.02] * len(pie_values),
                shadow=True,
                textprops={'fontsize': 10}
            )
            for autotext in autotexts:
                autotext.set_fontweight('bold')
            ax.axis('equal')

    elif chart_type == 'scatter':
        try:
            x_numeric = [float(x) for x in x_values]
            scatter = ax.scatter(x_numeric, y_values, c=colors, s=150, edgecolors='white',
                                linewidth=2, alpha=0.8)
        except (ValueError, TypeError):
            scatter = ax.scatter(range(len(y_values)), y_values, c=colors, s=150,
                                edgecolors='white', linewidth=2, alpha=0.8)
            ax.set_xticks(range(len(y_values)))
            ax.set_xticklabels(labels, rotation=45, ha='right')

        # Add data labels
        for i, (y, label) in enumerate(zip(y_values, labels)):
            ax.annotate(f'{y:.1f}', (i, y), textcoords="offset points",
                       xytext=(0, 10), ha='center', fontsize=9, fontweight='bold')

    elif chart_type == 'area':
        try:
            x_numeric = [float(x) for x in x_values]
            ax.fill_between(x_numeric, y_values, alpha=0.4, color=COLORS[0])
            ax.plot(x_numeric, y_values, linewidth=2, color=COLORS[0], label=legend_label or 'Data')
        except (ValueError, TypeError):
            x_range = range(len(y_values))
            ax.fill_between(x_range, y_values, alpha=0.4, color=COLORS[0])
            ax.plot(x_range, y_values, linewidth=2, color=COLORS[0], label=legend_label or 'Data')
            ax.set_xticks(range(len(y_values)))
            ax.set_xticklabels(labels, rotation=45, ha='right')

    # Set labels and title
    if title:
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
    if x_label and chart_type != 'pie':
        ax.set_xlabel(x_label, fontsize=12, fontweight='medium')
    if y_label and chart_type not in ['pie', 'horizontal_bar']:
        ax.set_ylabel(y_label, fontsize=12, fontweight='medium')

    # Add legend if applicable
    if legend_label and chart_type in ['line', 'area']:
        ax.legend(loc='best', fontsize=10)

    # Adjust layout
    plt.tight_layout()

    # Save to bytes buffer
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight', facecolor='white', edgecolor='none')
    buffer.seek(0)

    # Encode to base64
    image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')

    # Clean up
    plt.close(fig)

    return image_base64


def get_chart_types():
    """Return available chart types with display names."""
    return [
        ('line', 'Line Chart'),
        ('bar', 'Bar Chart'),
        ('horizontal_bar', 'Horizontal Bar Chart'),
        ('pie', 'Pie Chart'),
        ('scatter', 'Scatter Plot'),
        ('area', 'Area Chart'),
    ]
