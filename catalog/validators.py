from django.core.exceptions import ValidationError
def validate_image_size(image):
    max_mb=5
    if image.size > max_mb *1024*1024:
        raise ValidationError(f'Image size is too big. Max size is {max_mb} MB')