import pandas as pd

df = pd.read_csv("./data/raw_data_breaches.csv")
print(df.info())
print(df.head())


#transfroms pwn_count (changes K(thousand),M(million),B(billion) to appropriate number)
def convert_pwn_count(num):
    #checks if value has  k m or b, otherwise val < 1000
    if isinstance(num, str):
        num = num.strip().upper()
        if 'K' in num:
            return int(float(num.replace('K', '')) * 1_000)
        elif 'M' in num:
            return int(float(num.replace('M', '')) * 1_000_000)
        elif 'B' in num:
            return int(float(num.replace('B', '')) * 1_000_000_000)
    return num

df["pwn_count"] = df["pwn_count"].apply(convert_pwn_count)

#converting hibp_date and breach_date to datetime data types
df["hibp_date"] = pd.to_datetime(df["hibp_date"], format="%d-%b-%Y", errors="coerce")

df["breach_date"] = pd.to_datetime("01-" + df["breach_date"], format="%d-%b-%Y", errors="coerce")

print(df.info())
print(df.head())

#creates new column breach_year from breach_date 
df["breach_year"] = df["breach_date"].dt.year

#one-hot encoding for compromised_data
df["compromised_data_list"] = df["compromised_data"].str.split(", ")

# unique breach data types
all_types = set()
df["compromised_data_list"].dropna().apply(lambda x: all_types.update(x))
print(all_types)

# create all one-hot columns 
one_hot = pd.concat(
    {
        data_type: df["compromised_data_list"].apply(
            lambda x: data_type in x if isinstance(x, list) else False
        )
        for data_type in all_types
    },
    axis=1
)

df = pd.concat([df, one_hot], axis=1)
df = df.copy()

print(df.info())
print(df.head())

#most common compromised data types
exploded = df.explode("compromised_data_list")
print(exploded["compromised_data_list"].value_counts())

df.to_csv("./data/clean_data_breaches.csv", index=False)