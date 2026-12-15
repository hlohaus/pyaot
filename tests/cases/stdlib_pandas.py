import io

import numpy._core.numeric as npcore
import pandas as pd
from pandas import DataFrame, Series

print(npcore.array([1, 2, 3]).sum(), npcore.zeros(2).tolist())

df = pd.DataFrame({"a": [1, 2, 3, 4],
                   "b": [1.5, 2.5, 3.5, 4.5],
                   "c": ["x", "y", "x", "y"]})
print(df.shape, list(df.columns), len(df), "a" in df)
print(df["a"].tolist(), df["a"].sum(), df["a"].mean())
print(df["a"].dtype, df["b"].dtype)
print(df.head(2).to_dict("list"))
print(df.tail(1).to_dict("records"))
print(df.describe().to_dict())
print(df.sum(numeric_only=True).to_dict())
print(df[["a", "c"]].to_dict("list"))
print(df[df["a"].gt(2)].to_dict("list"))
print(df[df["c"].eq("x")]["b"].tolist())
print(df.groupby("c")["a"].sum().to_dict())
print(df.groupby("c").size().to_dict())
print(df.groupby("c")["b"].mean().to_dict())
print(df.sort_values("b", ascending=False)["a"].tolist())
print(df["c"].value_counts().to_dict())
print(df["a"].max(), df["a"].idxmax(), df["b"].median())

s = Series([10, 20, 30], index=["p", "q", "r"], name="v")
print(s.tolist(), s.loc["q"], s.iloc[2], s.index.tolist())
print((s + 5).tolist(), (s * 2).tolist(), s.gt(15).tolist())
print(s.sum(), s.mean(), s.describe().to_dict())

df2 = pd.DataFrame([{"a": 5, "c": "z"}, {"a": 6, "c": "x"}])
print(pd.concat([df, df2], ignore_index=True).shape)
left = pd.DataFrame({"k": [1, 2, 3], "v": ["a", "b", "c"]})
right = pd.DataFrame({"k": [2, 3, 4], "w": [20, 30, 40]})
print(pd.merge(left, right, on="k").to_dict("list"))
print(pd.merge(left, right, on="k",
               how="left").to_dict("list"))

csv_text = "a,b,c\n1,x,1.5\n2,y,2.5\n3,x,\n"
frame = pd.read_csv(io.StringIO(csv_text))
print(frame.to_dict("list"))
print(frame["a"].dtype, frame["a"].sum())
print(frame.dropna().to_dict("list"))
print(frame.fillna(0).to_dict("list"))
print(frame.isna().to_dict("list"))
print(frame.to_csv(index=False))
print(pd.read_csv(io.StringIO(csv_text),
                  index_col="a").index.tolist())

df["d"] = df["a"] * 10
print(df.to_dict("list"))
print(df.drop(columns=["d"]).shape)
print(df.rename(columns={"a": "A"}).columns.tolist())
print(df.assign(e=1)["e"].tolist())
print(df.set_index("c").index.tolist())
print(df.reset_index(drop=True).shape)
print([row["a"] for _, row in df.head(2).iterrows()])
print(df.iloc[0]["a"], df.loc[1, "b"], df.iloc[1:3].shape)
print(pd.isna(float("nan")), pd.notna(1.0))
print(DataFrame({"x": [1, 1, 2]}).drop_duplicates().shape)
print(df["a"].apply(lambda v: v + 100).tolist())
print(df["c"].str.upper().tolist())
