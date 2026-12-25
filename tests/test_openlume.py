"""OpenLume 简单自检：文件齐全、BOM 加总、固件安全上限未被改高。
运行：python3 tests/test_openlume.py（在仓库根目录或解压后的材料包目录）"""
import csv, pathlib, re, sys
root = pathlib.Path(__file__).resolve().parent.parent
fail = []
def check(name, ok):
    print(('PASS' if ok else 'FAIL'), name)
    if not ok: fail.append(name)

# 1. 关键文件齐全
for f in ['models/01_shell_main.stl','models/02_front_cover_quickrelease.stl',
          'firmware/lumenate_lite_esp32c3.ino','hardware/wiring_diagram.png',
          'docs/BOM_成本表.csv']:
    check(f'文件存在 {f}', (root/f).exists())

# 2. 固件安全上限
ino = (root/'firmware/lumenate_lite_esp32c3.ino').read_text()
duty = int(re.search(r'MAX_DUTY\s*=\s*(\d+)', ino).group(1))
check(f'LED占空比上限 {duty}/255 <= 140', duty <= 140)
check('单次时长上限 40 分钟', '40UL*60UL*1000UL' in ino)
check('温度上限 45C 熄光', 'MAX_TEMP_C' in ino and '45.0' in ino)
freqs = [float(x) for x in re.findall(r'\{\d+,([\d.]+)\}', ino)]
check(f'闪烁频率最高 {max(freqs)}Hz <= 20Hz', max(freqs) <= 20)

# 3. BOM 合计行存在
rows = list(csv.reader(open(root/'docs/BOM_成本表.csv', encoding='utf-8-sig')))
check('BOM 有合计行', any('合计' in ''.join(r) for r in rows))

print('\n结果：', '全部通过' if not fail else f'{len(fail)} 项失败')
sys.exit(1 if fail else 0)
