from setuptools import setup, find_packages

setup(
    name='djangotutorial',
    version='0.1',
    packages=find_packages(),
    include_package_data=True,
    description='A Django app to conduct web-based polls.',
    author='Your Name',
    author_email='yourname@example.com',
    install_requires=[
        'Django>=3.2',
    ],
    classifiers=[
        'Programming Language :: Python :: 3',
        'Framework :: Django',
        'Operating System :: OS Independent',
    ],
    python_requires='>=3.6',
)