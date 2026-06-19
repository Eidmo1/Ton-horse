from setuptools import setup, find_packages

setup(
    name='ton-work-bot',
    version='1.0.0',
    description='منصة خدمات حرة + إعلانات مدفوعة على TON',
    author='Your Name',
    packages=find_packages(),
    install_requires=[
        'python-telegram-bot==20.7',
        'requests==2.31.0',
    ],
    python_requires='>=3.8',
)
