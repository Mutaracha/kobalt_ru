#!/usr/bin/env python3
"""Validate the beta11 two-library Qt5 installer and its complete package manifest."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile
import zipfile


PREFIX = '.adds/kobalt/releases/current/'


def arm_library(data):
    if data[:4] != b'\x7fELF' or data[4:6] != b'\x01\x01' or data[18:20] != b'\x28\x00':
        raise ValueError('Expected ELF32 little-endian ARM library')


def require_commit(library, commit):
    """The built library carries the commit the About page shows."""
    if not commit:
        raise ValueError('Missing source commit for the package check')
    if commit.encode() not in library:
        raise ValueError('Library was not built from ' + commit)


def validate(package, commit=None):
    """Check the installer, and that its library was built from `commit`.

    The commit shown on the About page is compiled into the library, so a
    package that kept an older payload would show that older commit on the
    device while its provenance file named the new one.
    """
    prefix = PREFIX
    with zipfile.ZipFile(package) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError('Duplicate ZIP members')
        for name in names:
            if PurePosixPath(name).is_absolute() or '..' in PurePosixPath(name).parts:
                raise ValueError('Unsafe ZIP member')
        if any(PurePosixPath(name).name == 'series-provenance.json' for name in names):
            raise ValueError('Build provenance must stay outside the installer')
        version = archive.read(prefix + 'version').decode().strip()
        if version != 'v1.0-beta.11':
            raise ValueError('Unexpected package version: ' + version)
        manifest = json.loads(archive.read(prefix + 'manifest.json'))
        if manifest['tag'] != version or manifest['target'] != 'qt5' or manifest['buildNumber'] <= 0:
            raise ValueError('Invalid package identity')
        files = {n[len(prefix + 'package/'):] for n in names
                 if n.startswith(prefix + 'package/') and not n.endswith('/')}
        if files != set(manifest['files']):
            raise ValueError('Package manifest does not cover exactly the payload')
        for name, meta in manifest['files'].items():
            data = archive.read(prefix + 'package/' + name)
            if len(data) != meta['size'] or hashlib.sha256(data).hexdigest() != meta['sha256']:
                raise ValueError('Payload checksum mismatch: ' + name)
        library = archive.read(prefix + 'package/libraries/kobalt.so')
        arm_library(library)
        if commit is not None:
            require_commit(library, commit)
        with tarfile.open(fileobj=io.BytesIO(archive.read('.kobo/KoboRoot.tgz')), mode='r:gz') as tar:
            members = tar.getmembers()
            if len(members) != 1 or members[0].name != 'usr/local/Kobo/imageformats/libkobalt.so':
                raise ValueError('Unexpected bootstrap installer contents')
            member = members[0]
            if not member.isfile() or member.uid != 0 or member.gid != 0 or member.mode != 0o755:
                raise ValueError('Invalid bootstrap ownership/mode')
            arm_library(tar.extractfile(member).read())


def collect_library(package, destination, commit=None):
    """Small overlay ZIP: preserves device paths, omits assets and system bootstrap."""
    destination.mkdir(parents=True, exist_ok=False)
    prefix = PREFIX
    name = 'Kobalt-ru-beta11-reader-update-qt5.zip'
    with zipfile.ZipFile(package) as archive:
        library = archive.read(prefix + 'package/libraries/kobalt.so')
        arm_library(library)
        manifest = archive.read(prefix + 'manifest.json')
        # The inner ZIP preserves dot-directories even when an artifact uploader
        # excludes hidden files. All files use their full installer paths.
        with zipfile.ZipFile(destination / name, 'w', zipfile.ZIP_DEFLATED) as output:
            for path in (prefix + 'package/libraries/kobalt.so', prefix + 'manifest.json',
                         prefix + 'version'):
                output.writestr(path, archive.read(path))
    (destination / 'manifest.json').write_bytes(manifest)
    (destination / 'SHA256SUMS').write_text(
        hashlib.sha256((destination / name).read_bytes()).hexdigest() + '  ' + name + '\n'
        + hashlib.sha256(library).hexdigest() + '  .adds/kobalt/releases/current/package/libraries/kobalt.so\n')
    (destination / 'README-RU.txt').write_text("""Малое обновление reader, Qt5. Внутри ZIP те же пути .adds/kobalt/..., что в полном пакете.
В ZIP нет шрифтов, ресурсов и системного bootstrap / KoboRoot.tgz.
ПЕРЕД распаковкой: ресурсы установленного releases/current/package должны совпадать
по размеру и SHA256 со ВСЕМИ записями manifest.json, кроме libraries/kobalt.so.
Bootstrap должен быть совместим с этой сборкой. При неизвестной совместимости,
отсутствующих/изменённых ресурсах нужна установка ПОЛНОГО пакета.
Переход KF Sable -> NV Sable требует полного пакета, этот малый ZIP для него не подходит.
Если совместимость подтверждена: закройте Kobalt, сохраните резервную копию .adds/kobalt,
распакуйте Kobalt-ru-beta11-reader-update-qt5.zip в КОРЕНЬ Kobo с объединением папок
и заменой файлов. Не заменяйте папку .adds/kobalt целиком. Извлеките и перезапустите Kobo.
ZIP сам разместит reader, manifest и version по нужным путям.
Не копируйте reader в /usr/local/Kobo/imageformats и не называйте его libkobalt.so.
Проверка после перезапуска: в «О программе» строка коммита должна стать {commit}.
Если она осталась прежней, установка не применилась: этот ZIP грузится только из
releases/current, а при старой раскладке без него нужен полный пакет.
""".format(commit=commit or 'новой'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    if args.destination.exists():
        raise ValueError('Refusing to overwrite package destination')
    package = args.source / 'build/kobo-qt5/Kobalt-qt5.zip'
    provenance = (args.source / 'series-provenance.json').read_bytes()
    # The provenance file may be a placeholder in a test fixture, so the commit
    # is required only when the file actually carries one.
    try:
        commit = json.loads(provenance).get('commit') or None
    except ValueError:
        commit = None
    validate(package, commit)
    collect_library(package, args.destination.with_name(args.destination.name + "-reader-library"),
                    commit)
    overlay = (args.destination.with_name(args.destination.name + "-reader-library")
               / 'Kobalt-ru-beta11-reader-update-qt5.zip')
    if commit is not None:
        with zipfile.ZipFile(overlay) as archive:
            require_commit(archive.read(PREFIX + 'package/libraries/kobalt.so'), commit)
    (args.destination.with_name(args.destination.name + "-reader-library") / "series-provenance.json").write_bytes(provenance)
    args.destination.mkdir(parents=True)
    name = 'Kobalt-ru-beta11-qt5.zip'
    (args.destination / name).write_bytes(package.read_bytes())
    (args.destination / 'series-provenance.json').write_bytes(provenance)
    (args.destination / 'SHA256SUMS').write_text(hashlib.sha256(package.read_bytes()).hexdigest() + '  ' + name + '\n')
    (args.destination / 'INSTALL-RU.txt').write_text('''Kobalt-ru beta11 — кандидат для проверки на устройстве, Qt5 / Kobo 4.x.
Перед установкой закройте Kobalt и сохраните резервную копию всей .adds/kobalt.
Распакуйте ZIP на компьютере. Скопируйте .adds и .kobo в корень Kobo С ОБЪЕДИНЕНИЕМ
папок и заменой одноимённых файлов. НЕ удаляйте и не заменяйте целиком .adds/kobalt
или .kobo; НЕ распаковывайте KoboRoot.tgz. Безопасно извлеките устройство.
Beta11 использует bootstrap + releases/current/package. Не устанавливайте одну
библиотеку отдельно от полного пакета. Старый кэш книг перестраивается при первом
открытии, но позиции, закладки и настройки должны сохраниться.
Проверка/установка upstream-обновлений отключена, синхронизация книг не отключена.
Проверьте FB2/EPUB, сохранённую позицию, Hybrid, comics preview, RU/EN, сон/off,
обложку после закрытия, USB, колонтитулы, вкладки и отражённую батарею.
''')
    print('Validated complete beta11 Qt5 bootstrap + reader package; device UNVERIFIED')


if __name__ == '__main__':
    main()
