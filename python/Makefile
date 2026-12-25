PC = python
FC = gfortran
# Optional dependencies, e.g. make wrapper EXTRAS=[torch]
EXTRAS =

# With the runpath $ORIGIN, the libraries find each other in their own folder
wrapper:
	fpm install --compiler=$(FC) --profile=release \
		--link-flag '-Wl,-rpath,$$ORIGIN' --prefix=./pythermalfunctions/
	$(PC) -m pip install -e ".$(EXTRAS)"

clean:
	$(PC) -m pip uninstall pythermalfunctions
	rm -rf build
	rm -rf pythermalfunctions/lib
	rm -rf pythermalfunctions/include
