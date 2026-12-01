from setuptools import setup, find_packages

setup(
    name="cusc-idv",
    version="0.6.3",
    description="CUSC - Xac thuc danh tinh (CCCD) truoc khi cap chung chi",
    packages=find_packages(),
    include_package_data=True,
    # Can them (cai rieng, khong nang cap numpy):
    #   pip install --target vendor zxing-cpp==3.1.1
    entry_points={
        "lms.djangoapp": ["cusc_idv = cusc_idv.apps:CuscIdvConfig"],
    },
)
