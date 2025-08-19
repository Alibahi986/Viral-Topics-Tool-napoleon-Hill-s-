import streamlit as st
import requests
from datetime import datetime, timedelta

# YouTube API Key
API_KEY = "AIzaSyAnVRXLYfdatvNmkpjk1nXHWXxrZQHPNR8"
YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
YOUTUBE_VIDEO_URL = "https://www.googleapis.com/youtube/v3/videos"
YOUTUBE_CHANNEL_URL = "https://www.googleapis.com/youtube/v3/channels"

# Streamlit App Title
st.title("YouTube Viral Topics Tool")

# Input Fields
days = st.number_input("Enter Days to Search (1-30):", min_value=1, max_value=30, value=5)

# List of broader keywords
keywords = [ "Napoleon Hill", "Think and Grow Rich", "Positive Mental Attitude", "Success Philosophy", "Mastermind", "Self-Confidence", "Definite Chief Aim", "Autosuggestion", "Desire", "Faith", "Persistence", "Wealth Creation", "Personal Development", "Mindset Mastery", "Goal Setting", "Law of Attraction", "Visualization Techniques", "Success Habits", "Overcoming Fear", "Self-Discipline", "Financial Freedom", "Entrepreneurial Mindset", "Abundance Mindset", "Law of Success", "Think and Grow Rich Summary", "Napoleon Hill Quotes", "Napoleon Hill Motivation", "Napoleon Hill Principles", "Napoleon Hill Teachings", "Napoleon Hill Success", "Napoleon Hill Philosophy", "Napoleon Hill Audio", "Napoleon Hill Book Review", "Napoleon Hill Documentary", "Napoleon Hill Life Lessons", "Napoleon Hill Mindset", "Napoleon Hill Self-Help", "Napoleon Hill Success Stories", "Napoleon Hill Wealth", "Napoleon Hill Leadership", "Napoleon Hill Inspiration", "Napoleon Hill Mastermind", "Napoleon Hill Affirmations", "Napoleon Hill Visualization", "Napoleon Hill Success Principles", "Napoleon Hill Mindset Mastery", "Napoleon Hill Goal Setting", "Napoleon Hill Wealth Creation", "Napoleon Hill Personal Development", "Napoleon Hill Motivation", "Napoleon Hill Teachings", "Napoleon Hill Success", "Napoleon Hill Philosophy", "Napoleon Hill Audio", "Napoleon Hill Book Review", "Napoleon Hill Documentary", "Napoleon Hill Life Lessons", "Napoleon Hill Mindset", "Napoleon Hill Self-Help", "Napoleon Hill Success Stories", "Napoleon Hill Wealth", "Napoleon Hill Leadership", "Napoleon Hill Inspiration", "Napoleon Hill Mastermind", "Napoleon Hill Affirmations", "Napoleon Hill Visualization", "Napoleon Hill Success Principles", "Napoleon Hill Mindset Mastery", "Napoleon Hill Goal Setting", "Napoleon Hill Wealth Creation", "Napoleon Hill Personal Development", "Napoleon Hill Motivation", "Napoleon Hill Teachings", "Napoleon Hill Success", "Napoleon Hill Philosophy", "Napoleon Hill Audio", "Napoleon Hill Book Review", "Napoleon Hill Documentary", "Napoleon Hill Life Lessons", "Napoleon Hill Mindset", "Napoleon Hill Self-Help", "Napoleon Hill Success Stories", "Napoleon Hill Wealth", "Napoleon Hill Leadership", "Napoleon Hill Inspiration", "Napoleon Hill Mastermind", "Napoleon Hill Affirmations", "Napoleon Hill Visualization"
]
# Fetch Data Button
if st.button("Fetch Data"):
    try:
        # Calculate date range
        start_date = (datetime.utcnow() - timedelta(days=int(days))).isoformat("T") + "Z"
        all_results = []

        # Iterate over the list of keywords
        for keyword in keywords:
            st.write(f"Searching for keyword: {keyword}")

            # Define search parameters
            search_params = {
                "part": "snippet",
                "q": keyword,
                "type": "video",
                "order": "viewCount",
                "publishedAfter": start_date,
                "maxResults": 5,
                "key": API_KEY,
            }

            # Fetch video data
            response = requests.get(YOUTUBE_SEARCH_URL, params=search_params)
            data = response.json()

            # Check if "items" key exists
            if "items" not in data or not data["items"]:
                st.warning(f"No videos found for keyword: {keyword}")
                continue

            videos = data["items"]
            video_ids = [video["id"]["videoId"] for video in videos if "id" in video and "videoId" in video["id"]]
            channel_ids = [video["snippet"]["channelId"] for video in videos if "snippet" in video and "channelId" in video["snippet"]]

            if not video_ids or not channel_ids:
                st.warning(f"Skipping keyword: {keyword} due to missing video/channel data.")
                continue

            # Fetch video statistics
            stats_params = {"part": "statistics", "id": ",".join(video_ids), "key": API_KEY}
            stats_response = requests.get(YOUTUBE_VIDEO_URL, params=stats_params)
            stats_data = stats_response.json()

            if "items" not in stats_data or not stats_data["items"]:
                st.warning(f"Failed to fetch video statistics for keyword: {keyword}")
                continue

            # Fetch channel statistics
            channel_params = {"part": "statistics", "id": ",".join(channel_ids), "key": API_KEY}
            channel_response = requests.get(YOUTUBE_CHANNEL_URL, params=channel_params)
            channel_data = channel_response.json()

            if "items" not in channel_data or not channel_data["items"]:
                st.warning(f"Failed to fetch channel statistics for keyword: {keyword}")
                continue

            stats = stats_data["items"]
            channels = channel_data["items"]

            # Collect results
            for video, stat, channel in zip(videos, stats, channels):
                title = video["snippet"].get("title", "N/A")
                description = video["snippet"].get("description", "")[:200]
                video_url = f"https://www.youtube.com/watch?v={video['id']['videoId']}"
                views = int(stat["statistics"].get("viewCount", 0))
                subs = int(channel["statistics"].get("subscriberCount", 0))

                if subs < 3000:  # Only include channels with fewer than 3,000 subscribers
                    all_results.append({
                        "Title": title,
                        "Description": description,
                        "URL": video_url,
                        "Views": views,
                        "Subscribers": subs
                    })

        # Display results
        if all_results:
            st.success(f"Found {len(all_results)} results across all keywords!")
            for result in all_results:
                st.markdown(
                    f"**Title:** {result['Title']}  \n"
                    f"**Description:** {result['Description']}  \n"
                    f"**URL:** [Watch Video]({result['URL']})  \n"
                    f"**Views:** {result['Views']}  \n"
                    f"**Subscribers:** {result['Subscribers']}"
                )
                st.write("---")
        else:
            st.warning("No results found for channels with fewer than 3,000 subscribers.")

    except Exception as e:
        st.error(f"An error occurred: {e}")

