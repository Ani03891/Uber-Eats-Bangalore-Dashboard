import streamlit as st
import pandas as pd
import mysql.connector
import pymysql

st.title("UBER EATS BANGALORE DASHBOARD")

conn = pymysql.connect(
        host="localhost",
        user="root",
        password="12345678",
        database="uber_eats"
    )

st.success("MySQL Connected Successfully!")

page =st.sidebar.selectbox("Select Page",['DASHBOARD','Q&A ANALYTICS','ORDER ANALYTICS'])
if page == 'DASHBOARD':
    total_restaurants = pd.read_sql(
        "SELECT COUNT(*) AS total FROM restaurants",
        conn
    ).iloc[0]['total']

    avg_rating = pd.read_sql(
        "SELECT ROUND(AVG(rate),2) AS avg_rating FROM restaurants",
        conn
    ).iloc[0]['avg_rating']

    avg_cost = pd.read_sql(
        "SELECT ROUND(AVG(approx_cost_for_two_people),0) AS avg_cost FROM restaurants",
        conn
    ).iloc[0]['avg_cost']

    total_locations = pd.read_sql(
        "SELECT COUNT(DISTINCT location) AS total_locations FROM restaurants",
        conn
    ).iloc[0]['total_locations']

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Restaurants", total_restaurants)
    col2.metric("Avg Rating", avg_rating)
    col3.metric("Avg Cost", avg_cost)
    col4.metric("Locations", total_locations)

    locations = pd.read_sql(
        "SELECT DISTINCT location FROM restaurants ORDER BY location",
        conn
    )

    selected_location = st.sidebar.selectbox(
        "Select Location",
        locations["location"]
    )
    st.write("Selected Location:", selected_location)

    rest_types = pd.read_sql(
    "SELECT DISTINCT rest_type FROM restaurants ORDER BY rest_type",
    conn
    )

    selected_type = st.sidebar.selectbox(
    "Select Restaurant Type",
    rest_types["rest_type"]
    )

    selected_order = st.sidebar.selectbox(
    "Online Order",
    ["Yes", "No"]
    )

    query = f"""
    SELECT *
    FROM restaurants
    WHERE location = '{selected_location}'
    AND rest_type = '{selected_type}'
    AND online_order = '{selected_order}'
    """

    df = pd.read_sql(query, conn)

    st.write(f"Total Records Found: {len(df)}")

    st.dataframe(df)

elif page == 'Q&A ANALYTICS':

    st.header("Restaurant Business Analytics")

    question = st.selectbox(
    "Select a Question",
    [
        "Highest Rated Locations",
        "Over-Saturated Locations",
        "Online Ordering Impact",
        "Table Booking Impact",
        "Best Price Segment",
        "Price Segment Performance",
        "Most Common Cuisines",
        "Highest Rated Cuisines",
        "Niche High Performing Cuisines",
        "Cost vs Rating"
    ]
)

    if question == "Highest Rated Locations":

        query = """
        SELECT
            location,
            ROUND(AVG(rate),2) AS avg_rating,
            COUNT(*) AS restaurant_count
        FROM restaurants
        GROUP BY location
        HAVING COUNT(*) >= 5
        ORDER BY avg_rating DESC
        """

        result = pd.read_sql(query, conn)
        st.dataframe(result)
        st.bar_chart(
        result.set_index("location")["avg_rating"]
        )

    elif question == "Over-Saturated Locations":

        query = """
        SELECT
            location,
            COUNT(*) AS restaurant_count
        FROM restaurants
        GROUP BY location
        ORDER BY restaurant_count DESC
        """

        result = pd.read_sql(query, conn)
        st.dataframe(result)

    elif question == "Online Ordering Impact":

        query = """
        SELECT
            online_order,
            ROUND(AVG(rate),2) AS avg_rating,
            COUNT(*) AS restaurant_count
        FROM restaurants
        GROUP BY online_order
        """

        result = pd.read_sql(query, conn)
        st.dataframe(result)
        st.bar_chart(
        result.set_index("online_order")["avg_rating"]
        )

    elif question == "Table Booking Impact":

        query = """
        SELECT
            book_table,
            ROUND(AVG(rate),2) AS avg_rating,
            COUNT(*) AS restaurant_count
        FROM restaurants
        GROUP BY book_table
        """

        result = pd.read_sql(query, conn)
        st.dataframe(result)
        st.bar_chart(
        result.set_index("book_table")["avg_rating"]
        )

    elif question == "Best Price Segment":

        query = """
        SELECT
            price_segment,
            ROUND(AVG(rate),2) AS avg_rating,
            COUNT(*) AS restaurant_count
        FROM restaurants
        GROUP BY price_segment
        ORDER BY avg_rating DESC
        """

        result = pd.read_sql(query, conn)
        st.dataframe(result)
        st.bar_chart(
        result.set_index("price_segment")["avg_rating"]
        )

    elif question == "Most Common Cuisines":

        query = """
        SELECT
            cuisines,
            COUNT(*) AS restaurant_count
        FROM restaurants
        GROUP BY cuisines
        ORDER BY restaurant_count DESC
        LIMIT 20
        """

        result = pd.read_sql(query, conn)
        st.dataframe(result)
        st.bar_chart(
        result.set_index("cuisines")["restaurant_count"]
        )

    elif question == "Highest Rated Cuisines":

        query = """
        SELECT
            cuisines,
            ROUND(AVG(rate),2) AS avg_rating,
            COUNT(*) AS restaurant_count
        FROM restaurants
        GROUP BY cuisines
        HAVING COUNT(*) >= 5
        ORDER BY avg_rating DESC
        LIMIT 20
        """

        result = pd.read_sql(query, conn)
        st.dataframe(result)
        st.bar_chart(
        result.set_index("cuisines")["avg_rating"]
        )

    elif question == "Niche High Performing Cuisines":

        query = """
        SELECT
            cuisines,
            ROUND(AVG(rate),2) AS avg_rating,
            COUNT(*) AS restaurant_count
        FROM restaurants
        GROUP BY cuisines
        HAVING COUNT(*) BETWEEN 2 AND 20
        ORDER BY avg_rating DESC
        """

        result = pd.read_sql(query, conn)
        st.dataframe(result)
        st.bar_chart(
        result.set_index("cuisines")[["avg_rating", "restaurant_count"]]
        )
    elif question == "Cost vs Rating":

        query = """
        SELECT
            approx_cost_for_two_people,
            ROUND(AVG(rate),2) AS avg_rating,
            COUNT(*) AS restaurant_count
        FROM restaurants
        GROUP BY approx_cost_for_two_people
        ORDER BY approx_cost_for_two_people
        """

        result = pd.read_sql(query, conn)
        st.dataframe(result)
        st.line_chart(
        result.set_index("approx_cost_for_two_people")["avg_rating"]
        )

    elif question == "Price Segment Performance":

        query = """
        SELECT
            price_segment,
            ROUND(AVG(rate),2) AS avg_rating,
            MIN(rate) AS min_rating,
            MAX(rate) AS max_rating,
            COUNT(*) AS restaurant_count
        FROM restaurants
        GROUP BY price_segment
        """

        result = pd.read_sql(query, conn)
        st.dataframe(result)
        st.bar_chart(
        result.set_index("price_segment")["avg_rating"]
        )

elif page == 'ORDER ANALYTICS':
    st.header("Order Analytics")
    
    query = """
    SELECT location, COUNT(*) as restaurant_count
    FROM restaurants
    GROUP BY location
    ORDER BY restaurant_count DESC
    LIMIT 10
    """

    chart_df = pd.read_sql(query, conn)

    st.subheader("Top 10 Restaurant Locations")
    st.bar_chart(
        chart_df.set_index("location")["restaurant_count"]
    )
    