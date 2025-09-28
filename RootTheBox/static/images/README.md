# Images Folder Structure for Root the Box CTF

This folder contains all the images and visual assets for the Root the Box CTF platform.

## Folder Structure:

### `/static/images/`
- **banners/**: Competition banners, hero images, and promotional graphics
- **icons/**: Category icons, skill level indicators, and UI icons  
- **backgrounds/**: Background patterns and textures
- **logos/**: Platform logos and branding elements

## Usage:

To add images to your CTF platform:

1. **Banners** - Add competition banners to `/banners/`
   - Recommended size: 1920x1080 or 1200x600
   - Format: PNG, JPG, WebP

2. **Category Icons** - Add challenge category icons to `/icons/`
   - Recommended size: 256x256 or 512x512
   - Format: PNG with transparency

3. **Backgrounds** - Add background images to `/backgrounds/`
   - Recommended size: 1920x1080 minimum
   - Format: JPG, WebP for better performance

## Example Usage in Code:

```python
# In your templates, reference images like:
<img src="/static/images/banners/ctf-hero.jpg" alt="CTF Banner">
<img src="/static/images/icons/web-exploitation.png" alt="Web Category">
```

## Image Optimization Tips:

- Use WebP format for better compression
- Optimize images before uploading (TinyPNG, ImageOptim)
- Use appropriate sizes for different screen resolutions
- Consider lazy loading for better performance

## Current Status:
- Folder structure created ✅
- Sample images can be added as needed
- Platform supports image integration ✅