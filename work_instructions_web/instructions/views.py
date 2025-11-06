"""Views for Work Instructions Django App"""
from django.shortcuts import render
from django.http import JsonResponse, HttpResponse, FileResponse
from django.views.decorators.http import require_http_methods
from django.conf import settings
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import json
import os
import base64
import io
from datetime import datetime
from pathlib import Path
from PIL import Image

from .work_instruction import WorkInstruction, GeneralInfo, Step
from .services.excel_service import ExcelService


def index(request):
    """Main application page"""
    # Initialize session if needed
    if 'work_instruction' not in request.session:
        # Create empty work instruction in session
        wi = WorkInstruction()
        request.session['work_instruction'] = {
            'general_info': {
                'product_reference': '',
                'equipment_number': '',
                'operation': '',
                'client': '',
                'denumire': '',
                'revizie_data': '',
                'elaborat_de': '',
                'verificat_de': '',
                'aprobat_de': '',
                'avizat_ehs': ''
            },
            'steps': [],
            'version': '2.0.0'
        }

    return render(request, 'instructions/index.html', {
        'autosave_interval': settings.WI_AUTOSAVE_INTERVAL,
    })


@require_http_methods(["GET"])
def get_work_instruction(request):
    """Get current work instruction from session"""
    wi_data = request.session.get('work_instruction', {})
    return JsonResponse({
        'success': True,
        'data': wi_data
    })


@require_http_methods(["POST"])
def save_general_info(request):
    """Save general info to session"""
    try:
        data = json.loads(request.body)
        wi_data = request.session.get('work_instruction', {})
        wi_data['general_info'] = data
        request.session['work_instruction'] = wi_data
        request.session.modified = True

        return JsonResponse({
            'success': True,
            'data': wi_data['general_info']
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@require_http_methods(["POST"])
def add_step(request):
    """Add a new step"""
    try:
        wi_data = request.session.get('work_instruction', {})
        steps = wi_data.get('steps', [])

        # Create new step
        new_step = {
            'number': len(steps) + 1,
            'description': '',
            'key_points': '',
            'effect': 'Urmatorul proces este afectat',
            'image_path': None,
            'annotations_json': None,
            'notes': '',
            'is_completed': False
        }

        steps.append(new_step)
        wi_data['steps'] = steps
        request.session['work_instruction'] = wi_data
        request.session.modified = True

        return JsonResponse({
            'success': True,
            'step': new_step
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@require_http_methods(["PUT", "POST"])
def update_step(request, step_index):
    """Update a step's data"""
    try:
        data = json.loads(request.body)
        wi_data = request.session.get('work_instruction', {})
        steps = wi_data.get('steps', [])

        if 0 <= step_index < len(steps):
            # Update step fields
            step = steps[step_index]
            if 'description' in data:
                step['description'] = data['description']
            if 'key_points' in data:
                step['key_points'] = data['key_points']
            if 'effect' in data:
                step['effect'] = data['effect']
            if 'notes' in data:
                step['notes'] = data['notes']

            # Save annotations JSON
            if 'annotations_json' in data:
                step['annotations_json'] = data['annotations_json']

            # Save annotations image (PNG with annotations rendered)
            if 'annotations_image' in data and data['annotations_image'] and step.get('image_path'):
                try:
                    # Decode base64 image (remove data:image/png;base64, prefix)
                    annotations_image = data['annotations_image']
                    if ',' in annotations_image:
                        image_data = annotations_image.split(',')[1]
                    else:
                        image_data = annotations_image

                    image_bytes = base64.b64decode(image_data)

                    # Get the image file path
                    image_path = Path(settings.MEDIA_ROOT) / step['image_path']

                    # Save the composite image (original + annotations) to disk
                    with open(image_path, 'wb') as f:
                        f.write(image_bytes)

                    print(f"Saved annotated image for step {step_index + 1} to {image_path}")
                except Exception as img_error:
                    print(f"Warning: Could not save annotated image in update_step: {img_error}")

            wi_data['steps'] = steps
            request.session['work_instruction'] = wi_data
            request.session.modified = True

            return JsonResponse({
                'success': True,
                'step': step
            })
        else:
            return JsonResponse({
                'success': False,
                'error': 'Invalid step index'
            }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@require_http_methods(["DELETE", "POST"])
def delete_step(request, step_index):
    """Delete a step and renumber remaining steps"""
    try:
        wi_data = request.session.get('work_instruction', {})
        steps = wi_data.get('steps', [])

        if 0 <= step_index < len(steps):
            # Remove the step
            steps.pop(step_index)

            # Renumber remaining steps
            for i, step in enumerate(steps):
                step['number'] = i + 1

            wi_data['steps'] = steps
            request.session['work_instruction'] = wi_data
            request.session.modified = True

            return JsonResponse({
                'success': True,
                'steps': steps
            })
        else:
            return JsonResponse({
                'success': False,
                'error': 'Invalid step index'
            }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@require_http_methods(["POST"])
def reorder_steps(request):
    """Reorder steps based on provided order"""
    try:
        data = json.loads(request.body)
        new_order = data.get('order', [])  # List of step indices in new order

        wi_data = request.session.get('work_instruction', {})
        steps = wi_data.get('steps', [])

        if len(new_order) != len(steps):
            return JsonResponse({
                'success': False,
                'error': 'Invalid order array length'
            }, status=400)

        # Reorder steps
        reordered_steps = [steps[i] for i in new_order]

        # Renumber steps
        for i, step in enumerate(reordered_steps):
            step['number'] = i + 1

        wi_data['steps'] = reordered_steps
        request.session['work_instruction'] = wi_data
        request.session.modified = True

        return JsonResponse({
            'success': True,
            'steps': reordered_steps
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@require_http_methods(["POST"])
def upload_step_image(request, step_index):
    """Upload an image for a step"""
    try:
        if 'image' not in request.FILES:
            return JsonResponse({
                'success': False,
                'error': 'No image file provided'
            }, status=400)

        image_file = request.FILES['image']
        wi_data = request.session.get('work_instruction', {})
        steps = wi_data.get('steps', [])

        if not (0 <= step_index < len(steps)):
            return JsonResponse({
                'success': False,
                'error': 'Invalid step index'
            }, status=400)

        # Create session-specific upload directory
        session_id = request.session.session_key
        if not session_id:
            request.session.save()
            session_id = request.session.session_key

        upload_dir = Path(settings.MEDIA_ROOT) / 'uploads' / session_id
        upload_dir.mkdir(parents=True, exist_ok=True)

        # Generate filename
        file_extension = os.path.splitext(image_file.name)[1]
        filename = f'step_{step_index + 1}{file_extension}'
        file_path = upload_dir / filename

        # Save file
        with open(file_path, 'wb+') as destination:
            for chunk in image_file.chunks():
                destination.write(chunk)

        # Update step with image path
        relative_path = f'uploads/{session_id}/{filename}'
        steps[step_index]['image_path'] = relative_path

        wi_data['steps'] = steps
        request.session['work_instruction'] = wi_data
        request.session.modified = True

        return JsonResponse({
            'success': True,
            'image_path': relative_path,
            'image_url': f'{settings.MEDIA_URL}{relative_path}'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@require_http_methods(["DELETE", "POST"])
def delete_step_image(request, step_index):
    """Delete an image from a step"""
    try:
        wi_data = request.session.get('work_instruction', {})
        steps = wi_data.get('steps', [])

        if not (0 <= step_index < len(steps)):
            return JsonResponse({
                'success': False,
                'error': 'Invalid step index'
            }, status=400)

        step = steps[step_index]
        if step.get('image_path'):
            # Delete physical file
            file_path = Path(settings.MEDIA_ROOT) / step['image_path']
            if file_path.exists():
                file_path.unlink()

            # Clear image path and annotations
            step['image_path'] = None
            step['annotations_json'] = None

            wi_data['steps'] = steps
            request.session['work_instruction'] = wi_data
            request.session.modified = True

        return JsonResponse({
            'success': True
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@require_http_methods(["POST"])
def rotate_step_image(request, step_index):
    """Rotate step image by 90 degrees clockwise"""
    try:
        wi_data = request.session.get('work_instruction', {})
        steps = wi_data.get('steps', [])

        if not (0 <= step_index < len(steps)):
            return JsonResponse({
                'success': False,
                'error': 'Invalid step index'
            }, status=400)

        step = steps[step_index]
        if not step.get('image_path'):
            return JsonResponse({
                'success': False,
                'error': 'No image to rotate'
            }, status=400)

        # Open and rotate image
        file_path = Path(settings.MEDIA_ROOT) / step['image_path']
        if not file_path.exists():
            return JsonResponse({
                'success': False,
                'error': 'Image file not found'
            }, status=400)

        img = Image.open(file_path)
        img_rotated = img.rotate(-90, expand=True)  # -90 for clockwise
        img_rotated.save(file_path)

        return JsonResponse({
            'success': True,
            'image_url': f'{settings.MEDIA_URL}{step["image_path"]}?t={os.path.getmtime(file_path)}'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@require_http_methods(["POST"])
def save_step_annotations(request, step_index):
    """Save Fabric.js annotations for a step"""
    try:
        data = json.loads(request.body)
        annotations_json = data.get('annotations_json', '')
        annotations_image = data.get('annotations_image', '')  # Base64 PNG with annotations

        wi_data = request.session.get('work_instruction', {})
        steps = wi_data.get('steps', [])

        if not (0 <= step_index < len(steps)):
            return JsonResponse({
                'success': False,
                'error': 'Invalid step index'
            }, status=400)

        # Save JSON annotations
        steps[step_index]['annotations_json'] = annotations_json

        # If image data provided, save the rendered canvas image with annotations
        if annotations_image and steps[step_index].get('image_path'):
            try:
                # Decode base64 image (remove data:image/png;base64, prefix)
                if ',' in annotations_image:
                    image_data = annotations_image.split(',')[1]
                else:
                    image_data = annotations_image

                image_bytes = base64.b64decode(image_data)

                # Get the image file path
                image_path = Path(settings.MEDIA_ROOT) / steps[step_index]['image_path']

                # Save the composite image (original + annotations) to disk
                with open(image_path, 'wb') as f:
                    f.write(image_bytes)

                print(f"Saved annotated image for step {step_index + 1} to {image_path}")
            except Exception as img_error:
                print(f"Warning: Could not save annotated image: {img_error}")
                # Continue anyway - at least JSON is saved

        wi_data['steps'] = steps
        request.session['work_instruction'] = wi_data
        request.session.modified = True

        return JsonResponse({
            'success': True
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@require_http_methods(["POST"])
def generate_excel(request):
    """Generate Excel file from current work instruction"""
    try:
        # Get work instruction from session
        wi_data = request.session.get('work_instruction', {})
        if not wi_data:
            return JsonResponse({
                'success': False,
                'error': 'No work instruction data found'
            }, status=400)

        # Convert session data to WorkInstruction object
        general_info = GeneralInfo(**wi_data.get('general_info', {}))
        steps = [Step(**step_data) for step_data in wi_data.get('steps', [])]
        work_instruction = WorkInstruction(general_info=general_info, steps=steps)

        # Validate work instruction
        is_valid, errors = work_instruction.is_valid()
        if not is_valid:
            return JsonResponse({
                'success': False,
                'error': 'Invalid work instruction',
                'validation_errors': errors
            }, status=400)

        # Resolve image paths to absolute paths
        session_id = request.session.session_key
        for step in work_instruction.steps:
            if step.image_path:
                # Convert relative path to absolute path
                abs_path = Path(settings.MEDIA_ROOT) / step.image_path
                step.image_path = str(abs_path)

        # Initialize Excel service
        template_path = settings.WI_TEMPLATE_PATH
        excel_service = ExcelService(str(template_path))

        # Create output directory
        output_dir = Path(settings.MEDIA_ROOT) / 'generated' / session_id
        output_dir.mkdir(parents=True, exist_ok=True)

        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        operation = general_info.operation or 'WI'
        filename = f'WI_{operation}_{timestamp}.xlsx'
        output_path = output_dir / filename

        # Generate Excel file
        success, message = excel_service.generate(work_instruction, str(output_path))

        # Check if generation succeeded
        if not success:
            return JsonResponse({
                'success': False,
                'error': f'Excel generation failed: {message}'
            }, status=500)

        # Verify file exists and is valid
        if not output_path.exists():
            return JsonResponse({
                'success': False,
                'error': 'Generated file not found'
            }, status=500)

        # Return file as direct download using context manager
        with open(output_path, 'rb') as excel_file:
            response = HttpResponse(
                excel_file.read(),
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            return response

    except Exception as e:
        import traceback
        traceback.print_exc()
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)
