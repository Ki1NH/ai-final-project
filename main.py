# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import csv

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    for 인코딩 in ("utf-8-sig", "cp949", "utf-8"):
        try:
            with open(경로, encoding=인코딩) as f:
                return list(csv.DictReader(f))
        except UnicodeDecodeError:
            continue
        except FileNotFoundError:
            print("파일을 찾을 수 없습니다:", 경로)
            return []
    return []


def 정제(행들, 설정):
    """쓸 수 없는 행과 중복 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    본_행 = set()
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0, "중복 행": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        항목 = (행[설정["날짜열"]], 분류, 값)
        if 항목 in 본_행:
            버림["중복 행"] += 1
            continue

        본_행.add(항목)
        남김.append(항목)

    return 남김, 버림


def 표_출력(제목, 자료, 단위):
    """분류별 집계 결과를 내림차순으로 정렬해 출력한다."""
    print(f"\n[{제목}]")
    for 분류, 값 in sorted(자료.items(), key=lambda x: x[1], reverse=True):
        print(f"  {분류:<12} {값:>10,} {단위}")


def 요약(항목들):
    """정제된 항목들의 분류별 합계, 건수, 최댓값과 전체 평균을 계산한다."""
    합계, 건수, 최댓값 = {}, {}, {}
    전체합 = 0
    for _, 분류, 값 in 항목들:
        합계[분류] = 합계.get(분류, 0) + 값
        건수[분류] = 건수.get(분류, 0) + 1
        if 값 > 최댓값.get(분류, 0):
            최댓값[분류] = 값
        전체합 += 값
    평균 = 전체합 / len(항목들) if 항목들 else 0
    return 합계, 건수, 최댓값, 평균


def main():
    설정 = config.설정()
    행들 = 읽기(설정["파일"])
    if not 행들:
        return

    남김, 버림 = 정제(행들, 설정)
    합계, 건수, 최댓값, 평균 = 요약(남김)

    print(f"=== {설정['이름']} 분석 ===")
    print(f"읽은 행 수: {len(행들)}")
    print(f"분석할 행 수: {len(남김)}")
    버림_상세 = " · ".join(f"{k} {v}" for k, v in 버림.items())
    print(f"버린 행 수: {sum(버림.values())}  ({버림_상세})")

    단위 = 설정["단위"]
    표_출력("분류별 합계", 합계, 단위)
    표_출력("분류별 건수", 건수, "건")
    표_출력("분류별 최댓값", 최댓값, 단위)
    print(f"\n전체 평균: {평균:.1f} {단위}")


if __name__ == "__main__":
    main()