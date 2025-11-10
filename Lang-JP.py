# 事前に: dataclasses, janome, math, numexpr, numpy をインストール
from dataclasses import dataclass
from janome.tokenizer import Tokenizer
import numexpr as ne
import numpy as np
import sys  # コマンドラインからファイルを指定する用
import os   # ファイル存在チェックなどに使う

@dataclass
class Prog:
    order: str
    a: float
    b: float

    def __init__(self, a, b):
        self.order = ""
        self.a = a
        self.b = b
        self.tokenizer = Tokenizer()
        self.variables = {}  # 変数環境

    # --- 基本計算 ---
    def sum(self):
        return self.a + self.b

    def sub(self):
        return self.a - self.b

    def mul(self):
        return self.a * self.b

    def div(self):
        if self.b == 0:
            return "ゼロで割ることはできません。"
        return self.a / self.b

    def Calculate(self, expression):
        return ne.evaluate(expression, local_dict=self.variables)

    def Abs(self, n):
        return np.abs(n)

    def idx(self):
        return pow(self.a, self.b)

    # 再帰フィボナッチ（元のまま）
    def fib(self, n):
        if n == 0:
            return 0
        elif n == 1:
            return 1
        elif n > 0:
            return self.fib(n - 1) + self.fib(n - 2)
        else:
            return self.fib(n + 2) - self.fib(n + 1)

    def Count(self, s):
        return len(s)

    def Palindrome(self, s):
        if s == s[::-1]:
            print("この文字列は回文です。")
        else:
            print("この文字列は回文ではありません。")

    def Display(self, result):
        print(result)

    def CalDisplay(self, expression, result):
        print(f"{expression} = {result}")

    # =========================
    # 判定＋処理
    # =========================
    def is_assign(self, tokens):
        return "=" in tokens

    def handle_assign(self, line):
        try:
            var, value = line.split("=")
            var = var.strip()
            value = float(value.strip())
            self.variables[var] = value
            print(f"変数 {var} を {value} として登録しました。")
        except ValueError:
            print("変数登録が失敗しました。正しい形式で入力してください。(例: x=30)")

    def is_print(self, tokens):
        return "表示" in tokens

    def handle_print(self, line, tokens):
        if "：" in line:
            line = line.replace("：", ":")

        if ":" in line:
            message = line.split(":")[0]
        elif "と" in tokens:
            message = line.split("と")[0]
        elif "を" in tokens:
            message = line.split("を")[0]
        else:
            print("表示内容が認識できません。")
            return

        message = message.strip()
        if message in self.variables:
            print(f"変数 {message} の値は {self.variables[message]} です。")
        else:
            self.Display(message)

    def is_count_chars(self, tokens):
        return ("文字数" in tokens) and ("カウント" in tokens)

    def handle_count_chars(self, line, tokens):
        if "：" in line:
            line = line.replace("：", ":")

        try:
            if ":" in line:
                message = line.split(":")[0].strip()
            elif "の" in tokens:
                message = line.split("の")[0].strip()
            elif "を" in tokens:
                message = line.split("を")[0].strip()
            else:
                raise IndexError
            length = self.Count(message)
            print(f"入力した文字列の文字数は{length}です。")
        except IndexError:
            print("無効な入力です。『こんにちはの文字数をカウント』のように入力してください。")

    def is_palindrome(self, tokens):
        return "回文判定" in "".join(tokens)

    def handle_palindrome(self, line):
        message = line.split("回文判定")[0].strip()
        self.Palindrome(message)

    def is_fibonacci(self, tokens):
        return "フィボナッチ" in "".join(tokens)

    def handle_fibonacci(self, line, tokens):
        if "：" in line:
            line = line.replace("：", ":")

        try:
            joint = "".join(tokens)
            if "番目の" in joint:
                n = int(line.split("番目の")[0].strip())
            elif ":" in line:
                n = int(line.split(":")[0].strip())
            elif "の" in tokens:
                n = int(line.split("の")[0].strip())
            elif "番目" in tokens:
                n = int(line.split("番目")[0].strip())
            else:
                raise ValueError
            result = self.fib(n)
            print(f"{n}番目のフィボナッチ数は {result} です。")
        except (IndexError, ValueError):
            print("無効な入力です。『10番目のフィボナッチ』のように入力してください。")

    def is_abs(self, tokens):
        return "絶対値" in "".join(tokens)

    def handle_abs(self, line, tokens):
        if "：" in line:
            line = line.replace("：", ":")
        try:
            if ":" in line:
                n = int(line.split(":")[0].strip())
            elif "の" in tokens:
                n = int(line.split("の")[0].strip())
            else:
                raise ValueError
            result = self.Abs(n)
            print(f"{n}の絶対値は {result} です。")
        except (IndexError, ValueError):
            print("無効な入力です。『5の絶対値』のように入力してください。")

    def is_power(self, tokens):
        return ("の" in tokens) and ("乗" in tokens)

    def handle_power(self, line):
        try:
            num = line.split("の")
            self.a = float(num[0].strip())
            self.b = float(num[1].replace("乗", "").strip())
            result = self.idx()
            print(f"{self.a}の{self.b}乗の結果は {result} です。")
        except (ValueError, IndexError):
            print("入力が不正です。例: '2の10乗' の形式で入力してください。")

    def is_shisoku_mode(self, tokens):
        return "四則演算" in "".join(tokens)

    def handle_shisoku_mode(self):
        try:
            self.a = float(input("aの値: "))
            self.b = float(input("bの値: "))
        except ValueError:
            print("数値を入力してください。")
            return

        arithmetic = input("行いたい四則演算を入力してください(足す、引く、かける、割る): ")
        if "足す" in arithmetic:
            print(f"a + b = {self.sum()}")
        elif "引く" in arithmetic:
            print(f"a - b = {self.sub()}")
        elif "かける" in arithmetic:
            print(f"a * b = {self.mul()}")
        elif "割る" in arithmetic:
            print(f"a / b = {self.div()}")
        else:
            print("無効な命令です。")

    def is_add_sentence(self, tokens):
        return ("足し算" in tokens or "加算" in tokens or "足す" in tokens
                or "たし算" in tokens or "たす" in tokens)

    def handle_add_sentence(self, line, tokens):
        try:
            if "と" in tokens and ("を" in tokens or "の" in tokens):
                if "を" in tokens:
                    numbers = line.split("と")
                    self.a = float(numbers[0].strip())
                    self.b = float(numbers[1].split("を")[0].strip())
                else:
                    numbers = line.split("と")
                    self.a = float(numbers[0].strip())
                    self.b = float(numbers[1].split("の")[0].strip())
            else:
                raise ValueError
            result = self.sum()
            print(f"{self.a} + {self.b} = {result}")
        except (ValueError, IndexError):
            print("入力が不正です。『3と4を足し算』のように入力してください。")

    def is_sub_sentence(self, tokens):
        return ("引き算" in tokens or "減算" in tokens or "引く" in tokens or "ひく" in tokens or "から" in tokens)

    def handle_sub_sentence(self, line, tokens):
        try:
            if "と" in tokens and ("を" in tokens or "の" in tokens):
                if "を" in tokens:
                    numbers = line.split("と")
                    self.a = float(numbers[0].strip())
                    self.b = float(numbers[1].split("を")[0].strip())
                else:
                    numbers = line.split("と")
                    self.a = float(numbers[0].strip())
                    self.b = float(numbers[1].split("の")[0].strip())
            elif "から" in tokens and ("を" in tokens or "の" in tokens):
                numbers = line.split("から")
                self.a = float(numbers[0].strip())
                if "を" in tokens:
                    self.b = float(numbers[1].split("を")[0].strip())
                else:
                    self.b = float(numbers[1].split("の")[0].strip())
            else:
                raise ValueError
            result = self.sub()
            print(f"{self.a} - {self.b} = {result}")
        except (ValueError, IndexError):
            print("入力が不正です。『10から3を引く』のように入力してください。")

    def is_mul_sentence(self, tokens):
        return ("掛け算" in tokens or "かけ算" in tokens or "乗算" in tokens
                or "掛ける" in tokens or "かける" in tokens)

    def handle_mul_sentence(self, line, tokens):
        try:
            if "と" in tokens and ("を" in tokens or "の" in tokens):
                numbers = line.split("と")
                self.a = float(numbers[0].strip())
                if "を" in tokens:
                    self.b = float(numbers[1].split("を")[0].strip())
                else:
                    self.b = float(numbers[1].split("の")[0].strip())
            else:
                raise ValueError
            result = self.mul()
            print(f"{self.a} * {self.b} = {result}")
        except (ValueError, IndexError):
            print("入力が不正です。『3と4をかけ算』のように入力してください。")

    def is_div_sentence(self, tokens):
        return ("割り算" in tokens or "除算" in tokens or "割る" in tokens or "わる" in tokens)

    def handle_div_sentence(self, line, tokens):
        try:
            if "と" in tokens and ("を" in tokens or "の" in tokens):
                numbers = line.split("と")
                self.a = float(numbers[0].strip())
                if "を" in tokens:
                    self.b = float(numbers[1].split("を")[0].strip())
                else:
                    self.b = float(numbers[1].split("の")[0].strip())
            elif "から" in tokens and ("を" in tokens or "の" in tokens):
                numbers = line.split("から")
                self.a = float(numbers[0].strip())
                if "を" in tokens:
                    self.b = float(numbers[1].split("を")[0].strip())
                else:
                    self.b = float(numbers[1].split("の")[0].strip())
            elif "を" in tokens and "で" in tokens:
                numbers = line.split("を")
                self.a = float(numbers[0].strip())
                self.b = float(numbers[1].split("で")[0].strip())
            else:
                raise ValueError
            result = self.div()
            print(f"{self.a} ÷ {self.b} = {result}")
        except (ValueError, IndexError):
            print("入力が不正です。『10を2で割る』のように入力してください。")

    def is_expression(self, tokens):
        return ("+" in tokens) or ("-" in tokens) or ("*" in tokens) or ("/" in tokens)

    def handle_expression(self, line):
        try:
            result = self.Calculate(line)
            self.CalDisplay(line, result)
        except ValueError:
            print("無効な入力です。数値のみを入力してください。")
        except ZeroDivisionError:
            print("ゼロで割ることはできません。")
        except Exception as e:
            print(f"エラー: {str(e)}")

    # ★ ファイルを開く命令を判定
    def is_open_file(self, tokens):
        # ざっくり「を」と「開く」が入っていたらファイルオープンとみなす
        return ("を" in tokens) and ("開く" in tokens)

    def handle_open_file(self, line):
        # 「filenameを開く」の「を開く」より前をファイル名とする
        # 全角を考慮したいならここで置換してもいい
        if "を開く" in line:
            filename = line.split("を開く")[0].strip()
        else:
            # 念のためスペース区切りにも対応
            parts = line.split()
            filename = parts[0].strip()

        if not filename:
            print("ファイル名が読み取れませんでした。『sample.txtを開く』のように入力してください。")
            return

        print(f"ファイル『{filename}』を開きます。")
        self.run_file(filename)

    # --- 1行処理 ---
    def process_one_line(self, line: str) -> bool:
        line = line.strip()
        if line == "":
            return True
        if line == "終了":
            print("プログラムを終了します。")
            return False

        tokens = [token.surface for token in self.tokenizer.tokenize(line)]
        print(f"解析結果: {tokens}")

        #--命令の実行(ここから)-----------------------------------------------------------------------
        # ここで「ファイルを開く」を先に見る
        if self.is_open_file(tokens):
            self.handle_open_file(line)
            return True  # ファイルを開いてもREPL自体は続ける

        if self.is_assign(tokens):
            self.handle_assign(line)

        elif self.is_print(tokens):
            self.handle_print(line, tokens)

        elif self.is_count_chars(tokens):
            self.handle_count_chars(line, tokens)

        elif self.is_palindrome(tokens):
            self.handle_palindrome(line)

        elif self.is_fibonacci(tokens):
            self.handle_fibonacci(line, tokens)

        elif self.is_abs(tokens):
            self.handle_abs(line, tokens)

        elif self.is_power(tokens):
            self.handle_power(line)

        elif self.is_shisoku_mode(tokens):
            self.handle_shisoku_mode()

        elif self.is_add_sentence(tokens):
            self.handle_add_sentence(line, tokens)

        elif self.is_sub_sentence(tokens):
            self.handle_sub_sentence(line, tokens)

        elif self.is_mul_sentence(tokens):
            self.handle_mul_sentence(line, tokens)

        elif self.is_div_sentence(tokens):
            self.handle_div_sentence(line, tokens)

        elif self.is_expression(tokens):
            self.handle_expression(line)

        elif "終了" in tokens:
            print("プログラムを終了します。")
            return False
        else:
            print("命令が認識できません。")

        return True
        #--命令の実行(ここまで)-----------------------------------------------------------------------

    # --- 対話モード ---
    def Process_order(self):
        while True:
            line = input("命令を入力してください(終了するには「終了」と入力): ")
            cont = self.process_one_line(line)
            if not cont:
                break

    # --- ファイル実行モード ---
    def run_file(self, path: str):
        try:
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip().startswith("#"):
                        continue
                    cont = self.process_one_line(line)
                    if not cont:
                        break
        except FileNotFoundError:
            print(f"ファイルが開けませんでした: {path}")

# 実行部
if __name__ == "__main__":
    prog = Prog(0, 0)
    # python script.py commands.txt でも一応動くようにしておく
    if len(sys.argv) >= 2:
        prog.run_file(sys.argv[1])
    else:
        prog.Process_order()
