from setuptools import find_packages, setup

setup(
    name="cusc-certificate",
    version="2.1.0",
    description="CUSC - Chung chi: QR xac thuc, phoi va vi tri (Open edX Filter)",
    packages=find_packages(),
    include_package_data=True,
    install_requires=["qrcode==8.2"],  # Pillow da co san trong Open edX
    entry_points={
        "lms.djangoapp": ["cusc_cert = cusc_cert.apps:CuscCertConfig"],
    },
)
