import io
import numpy as np
from PIL import Image
import pytest
from core.images import prepare_image


def image_blob(fmt="JPEG",size=(80,50),**kwargs):
    output=io.BytesIO()
    Image.new("RGB",size,(90,170,80)).save(output,format=fmt,**kwargs)
    return output.getvalue()


@pytest.mark.parametrize("fmt",["JPEG","PNG","WEBP"])
def test_valid_formats_and_single_normalization(fmt):
    result=prepare_image(image_blob(fmt))
    assert result.format==fmt and (result.width,result.height)==(80,50)
    assert result.tensor.shape==(1,224,224,3) and result.tensor.dtype==np.float32
    assert result.tensor.min()>=-1 and result.tensor.max()<=1
    with Image.open(io.BytesIO(image_blob(fmt))) as source:
        expected=np.asarray(source.convert("RGB").resize((224,224),Image.Resampling.BILINEAR),dtype=np.float32)[None]/np.float32(127.5)-np.float32(1)
    np.testing.assert_array_equal(result.tensor,expected)


@pytest.mark.parametrize("blob",[b"",b"corrupt jpg",b"x"*(8*1024*1024+1)])
def test_invalid_files_rejected(blob):
    with pytest.raises(ValueError): prepare_image(blob)


def test_oversized_pixels_and_unsupported_format():
    with pytest.raises(ValueError,match="20 megapiksel"):
        prepare_image(image_blob("PNG",(5000,4001)))
    with pytest.raises(ValueError): prepare_image(image_blob("GIF"))


def test_animation_rejected_and_exif_applied():
    output=io.BytesIO()
    first=Image.new("RGB",(20,20),"red")
    first.save(output,format="PNG",save_all=True,append_images=[Image.new("RGB",(20,20),"blue")],duration=100,loop=0)
    with pytest.raises(ValueError,match="animasi"): prepare_image(output.getvalue())
    exif=Image.Exif();exif[274]=6
    result=prepare_image(image_blob("JPEG",(80,50),exif=exif))
    assert (result.width,result.height)==(50,80)
