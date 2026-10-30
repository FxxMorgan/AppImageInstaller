Name:           appimage-installer
Version:        1.0.0
Release:        1%{?dist}
Summary:        Modern AppImage installer and manager with GTK4/Libadwaita GUI and CLI
License:        MIT
URL:            https://github.com/FxxMorgan/AppImageInstaller
BuildArch:      noarch

Requires:       python3
Requires:       python3-gobject
Requires:       gtk4
Requires:       libadwaita
Requires:       fuse-libs
Requires:       desktop-file-utils
Requires:       hicolor-icon-theme

%description
AppImage Installer is a desktop and terminal utility for Fedora and Linux GNOME
that seamlessly integrates AppImages into the system, creates terminal commands,
and guarantees trusted desktop icons.

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}%{_bindir}
mkdir -p %{buildroot}%{_datadir}/appimage-installer/appimage_installer
mkdir -p %{buildroot}%{_datadir}/applications
mkdir -p %{buildroot}%{_datadir}/icons/hicolor/scalable/apps

# Copy code
cp -r %{_sourcedir}/appimage_installer/* %{buildroot}%{_datadir}/appimage-installer/appimage_installer/
install -m 755 %{_sourcedir}/bin/appimage-installer %{buildroot}%{_bindir}/appimage-installer
ln -sf appimage-installer %{buildroot}%{_bindir}/appimage-install

# Desktop and icons
install -m 644 %{_sourcedir}/assets/appimage-installer.desktop %{buildroot}%{_datadir}/applications/
install -m 644 %{_sourcedir}/assets/appimage-installer.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/

%post
/usr/bin/update-desktop-database &> /dev/null || :
/usr/bin/gtk-update-icon-cache %{_datadir}/icons/hicolor &> /dev/null || :

%postun
/usr/bin/update-desktop-database &> /dev/null || :
/usr/bin/gtk-update-icon-cache %{_datadir}/icons/hicolor &> /dev/null || :

%files
%{_bindir}/appimage-installer
%{_bindir}/appimage-install
%{_datadir}/appimage-installer
%{_datadir}/applications/appimage-installer.desktop
%{_datadir}/icons/hicolor/scalable/apps/appimage-installer.svg

%changelog
* Wed Oct 29 2026 Fernando Solis Morgan <feer@fxxmorgan.qzz.io> - 1.0.0-1
- Initial release
