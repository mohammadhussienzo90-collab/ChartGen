import json
import base64
from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_protect
from .chart_generator import generate_chart, get_chart_types


def home(request):
    """Home page with chart generator interface."""
    context = {
        'chart_types': get_chart_types(),
    }
    return render(request, 'home.html', context)


@require_POST
@csrf_protect
def generate(request):
    """Generate chart from submitted data."""
    try:
        data = json.loads(request.body)

        chart_type = data.get('chart_type', 'bar')
        data_points = data.get('data_points', [])
        title = data.get('title', '')
        x_label = data.get('x_label', '')
        y_label = data.get('y_label', '')
        legend_label = data.get('legend_label', '')

        if not data_points:
            return JsonResponse({
                'success': False,
                'error': 'Please add at least one data point.'
            }, status=400)

        # Generate the chart
        image_base64 = generate_chart(
            chart_type=chart_type,
            data_points=data_points,
            title=title,
            x_label=x_label,
            y_label=y_label,
            legend_label=legend_label
        )

        if image_base64:
            return JsonResponse({
                'success': True,
                'image': f'data:image/png;base64,{image_base64}'
            })
        else:
            return JsonResponse({
                'success': False,
                'error': 'Failed to generate chart. Please check your data.'
            }, status=400)

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid request data.'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'An error occurred: {str(e)}'
        }, status=500)


@require_POST
@csrf_protect
def download(request):
    """Download generated chart as PNG."""
    try:
        data = json.loads(request.body)
        image_data = data.get('image', '')

        if not image_data:
            return JsonResponse({'error': 'No image data provided.'}, status=400)

        # Remove data URL prefix if present
        if image_data.startswith('data:image/png;base64,'):
            image_data = image_data.replace('data:image/png;base64,', '')

        # Decode base64
        image_bytes = base64.b64decode(image_data)

        # Create response
        response = HttpResponse(image_bytes, content_type='image/png')
        filename = data.get('filename', 'chart') + '.png'
        response['Content-Disposition'] = f'attachment; filename="{filename}"'

        return response

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
