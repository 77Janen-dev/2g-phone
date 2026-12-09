@echo off
pushd "%~dp0"
python -X utf8 twogphone.py chat --open %*
popd
