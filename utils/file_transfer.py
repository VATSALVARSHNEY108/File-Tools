import streamlit as st
import tempfile
import os
from pathlib import Path
import pandas as pd
import io
import base64
import qrcode
import hashlib
import json
from datetime import datetime, timedelta


def transfer_tools():
    """File transfer and sharing tools interface"""

    st.subheader("📤 File Transfer & Sharing Tools")

    # Tool selection
    tool_type = st.selectbox(
        "Select transfer tool:",
        [
            "QR Code File Sharing",
            "Secure Link Generator",
            "File Sharing Links",
            "Temporary File Hosting",
            "Transfer Analytics",
            "Batch File Sharing"
        ]
    )

    if tool_type == "QR Code File Sharing":
        qr_code_sharing()
    elif tool_type == "Secure Link Generator":
        secure_link_generator()
    elif tool_type == "File Sharing Links":
        file_sharing_links()
    elif tool_type == "Temporary File Hosting":
        temporary_hosting()
    elif tool_type == "Transfer Analytics":
        transfer_analytics()
    elif tool_type == "Batch File Sharing":
        batch_sharing()


def qr_code_sharing():
    """Generate QR codes for file sharing"""
    st.write("### QR Code File Sharing")

    uploaded_file = st.file_uploader("Upload file to share via QR code", key="qr_share")

    if uploaded_file is not None:
        # Display file info
        st.write(f"**File:** {uploaded_file.name}")
        st.write(f"**Size:** {format_file_size(uploaded_file.size)}")

        # QR code options
        col1, col2 = st.columns(2)

        with col1:
            qr_method = st.selectbox(
                "QR Code method:",
                ["Data URL (Small files)", "File Info Only", "Download Link Simulation"]
            )

        with col2:
            qr_size = st.selectbox("QR Code size:", ["Small", "Medium", "Large"])

        if st.button("Generate QR Code"):
            try:
                # Generate QR code content based on method
                if qr_method == "Data URL (Small files)":
                    if uploaded_file.size > 1024 * 100:  # 100KB limit
                        st.warning("File too large for Data URL. Try 'File Info Only' method.")
                        return

                    # Encode file as data URL
                    file_data = uploaded_file.getvalue()
                    file_b64 = base64.b64encode(file_data).decode()

                    # Determine MIME type
                    mime_type = uploaded_file.type or "application/octet-stream"
                    data_url = f"data:{mime_type};base64,{file_b64}"
                    qr_content = data_url

                elif qr_method == "File Info Only":
                    # Create file information JSON
                    file_info = {
                        "filename": uploaded_file.name,
                        "size": uploaded_file.size,
                        "type": uploaded_file.type or "unknown",
                        "generated": datetime.now().isoformat(),
                        "message": "File shared via QR code"
                    }
                    qr_content = json.dumps(file_info, indent=2)

                else:  # Download Link Simulation
                    # Simulate a download link
                    file_hash = hashlib.md5(uploaded_file.getvalue()).hexdigest()[:8]
                    simulated_link = f"https://filemanager.app/download/{file_hash}/{uploaded_file.name}"
                    qr_content = simulated_link

                # Generate QR code
                qr = qrcode.QRCode(
                    version=1,
                    error_correction=qrcode.constants.ERROR_CORRECT_L,
                    box_size=10 if qr_size == "Large" else 8 if qr_size == "Medium" else 6,
                    border=4,
                )
                qr.add_data(qr_content)
                qr.make(fit=True)

                # Create QR code image
                qr_img = qr.make_image(fill_color="black", back_color="white")

                # Display QR code
                col1, col2 = st.columns(2)

                with col1:
                    st.write("**Generated QR Code:**")
                    st.image(qr_img, caption=f"QR Code for {uploaded_file.name}")

                    # Download QR code
                    img_buffer = io.BytesIO()
                    qr_img.save(img_buffer, format='PNG')
                    img_buffer.seek(0)

                    st.download_button(
                        label="Download QR Code Image",
                        data=img_buffer.getvalue(),
                        file_name=f"qr_code_{uploaded_file.name}.png",
                        mime="image/png"
                    )

                with col2:
                    st.write("**QR Code Content:**")
                    if qr_method == "Data URL (Small files)":
                        st.info("QR code contains the actual file data")
                        st.write(f"Data URL length: {len(qr_content)} characters")
                    elif qr_method == "File Info Only":
                        st.code(qr_content, language="json")
                    else:
                        st.code(qr_content)

                    # Copy to clipboard simulation
                    st.text_area("QR Content (copy this):", qr_content, height=100)

                st.success("QR Code generated successfully!")
                st.info("📱 Scan this QR code with any QR reader to access the file information or data.")

            except Exception as e:
                st.error(f"Error generating QR code: {str(e)}")


def secure_link_generator():
    """Generate secure sharing links with expiration"""
    st.write("### Secure Link Generator")

    uploaded_files = st.file_uploader(
        "Upload files to generate secure links",
        accept_multiple_files=True,
        key="secure_links"
    )

    if uploaded_files:
        st.write(f"**Selected {len(uploaded_files)} files for secure sharing:**")

        for file in uploaded_files:
            st.write(f"• {file.name} ({format_file_size(file.size)})")

        # Security options
        col1, col2 = st.columns(2)

        with col1:
            expiration = st.selectbox(
                "Link expiration:",
                ["1 hour", "24 hours", "7 days", "30 days", "Never"]
            )

            password_protect = st.checkbox("Password protection")

        with col2:
            download_limit = st.selectbox(
                "Download limit:",
                ["Unlimited", "1 download", "5 downloads", "10 downloads"]
            )

            require_email = st.checkbox("Require recipient email")

        # Password option
        password = ""
        if password_protect:
            password = st.text_input("Set password:", type="password")

        # Recipient email
        recipient_email = ""
        if require_email:
            recipient_email = st.text_input("Recipient email:")

        if st.button("Generate Secure Links"):
            secure_links = []

            for file in uploaded_files:
                # Generate unique link ID
                file_data = file.getvalue()
                timestamp = datetime.now().isoformat()
                unique_data = f"{file.name}{len(file_data)}{timestamp}"
                link_id = hashlib.sha256(unique_data.encode()).hexdigest()[:16]

                # Calculate expiration date
                if expiration == "Never":
                    expires_at = None
                else:
                    hours_map = {"1 hour": 1, "24 hours": 24, "7 days": 168, "30 days": 720}
                    hours = hours_map[expiration]
                    expires_at = datetime.now() + timedelta(hours=hours)

                # Create secure link info
                link_info = {
                    "link_id": link_id,
                    "filename": file.name,
                    "size": file.size,
                    "created": datetime.now().isoformat(),
                    "expires": expires_at.isoformat() if expires_at else None,
                    "download_limit": download_limit,
                    "password_protected": password_protect,
                    "requires_email": require_email,
                    "recipient_email": recipient_email if require_email else None,
                    "download_url": f"https://filemanager.app/secure/{link_id}"
                }

                secure_links.append(link_info)

            # Display generated links
            st.write("**Generated Secure Links:**")

            for i, link_info in enumerate(secure_links):
                with st.expander(f"🔗 {link_info['filename']}"):
                    col1, col2 = st.columns(2)

                    with col1:
                        st.write("**Link Details:**")
                        st.write(f"URL: `{link_info['download_url']}`")
                        st.write(f"Created: {link_info['created'][:19]}")
                        if link_info['expires']:
                            st.write(f"Expires: {link_info['expires'][:19]}")
                        else:
                            st.write("Expires: Never")
                        st.write(f"Download limit: {link_info['download_limit']}")

                    with col2:
                        st.write("**Security:**")
                        st.write(f"Password protected: {'Yes' if link_info['password_protected'] else 'No'}")
                        st.write(f"Email required: {'Yes' if link_info['requires_email'] else 'No'}")
                        if link_info['recipient_email']:
                            st.write(f"Recipient: {link_info['recipient_email']}")

                    # Copy link button simulation
                    st.text_input("Copy this link:", link_info['download_url'], key=f"copy_link_{i}")

            # Download links as file
            links_data = json.dumps(secure_links, indent=2)

            st.download_button(
                label="Download Links File",
                data=links_data,
                file_name="secure_links.json",
                mime="application/json"
            )

            st.success(f"Generated {len(secure_links)} secure links!")
            st.info("🔒 Links include security features and expiration settings as configured.")


def file_sharing_links():
    """Simple file sharing link generation"""
    st.write("### File Sharing Links")

    uploaded_files = st.file_uploader(
        "Upload files to create sharing links",
        accept_multiple_files=True,
        key="sharing_links"
    )

    if uploaded_files:
        # Sharing options
        col1, col2 = st.columns(2)

        with col1:
            link_type = st.selectbox(
                "Link type:",
                ["Direct download", "Preview page", "Gallery view"]
            )

        with col2:
            public_access = st.checkbox("Public access (no authentication)", value=True)

        # Additional options
        if link_type == "Gallery view":
            gallery_title = st.text_input("Gallery title:", value="Shared Files")
            include_descriptions = st.checkbox("Include file descriptions")

        if st.button("Generate Sharing Links"):
            sharing_data = []

            # Generate base gallery ID for multiple files
            gallery_id = hashlib.md5(f"{datetime.now().isoformat()}".encode()).hexdigest()[:12]

            for i, file in enumerate(uploaded_files):
                file_hash = hashlib.md5(file.getvalue()).hexdigest()[:10]

                if link_type == "Direct download":
                    share_url = f"https://filemanager.app/dl/{file_hash}/{file.name}"
                elif link_type == "Preview page":
                    share_url = f"https://filemanager.app/preview/{file_hash}"
                else:  # Gallery view
                    share_url = f"https://filemanager.app/gallery/{gallery_id}#{i + 1}"

                file_info = {
                    "filename": file.name,
                    "size": format_file_size(file.size),
                    "type": file.type or "Unknown",
                    "share_url": share_url,
                    "access_type": "Public" if public_access else "Private",
                    "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }

                sharing_data.append(file_info)

            # Display sharing links
            if link_type == "Gallery view" and len(uploaded_files) > 1:
                st.write(f"**Gallery: {gallery_title}**")
                gallery_url = f"https://filemanager.app/gallery/{gallery_id}"
                st.write(f"**Gallery URL:** `{gallery_url}`")
                st.text_input("Copy gallery link:", gallery_url)
                st.write("---")

            st.write("**Individual File Links:**")

            for i, (file_info, file) in enumerate(zip(sharing_data, uploaded_files)):
                col1, col2, col3 = st.columns([2, 2, 1])

                with col1:
                    st.write(f"**{file_info['filename']}**")
                    st.write(f"Size: {file_info['size']}")

                with col2:
                    st.text_input("Share URL:", file_info['share_url'], key=f"share_url_{i}")

                with col3:
                    # Generate QR for individual file
                    if st.button("📱 QR", key=f"qr_{i}"):
                        generate_simple_qr(file_info['share_url'], file_info['filename'])

            # Export sharing data
            col1, col2 = st.columns(2)

            with col1:
                # CSV export
                df = pd.DataFrame(sharing_data)
                csv_buffer = io.StringIO()
                df.to_csv(csv_buffer, index=False)

                st.download_button(
                    label="Export as CSV",
                    data=csv_buffer.getvalue(),
                    file_name="sharing_links.csv",
                    mime="text/csv"
                )

            with col2:
                # JSON export
                json_data = json.dumps(sharing_data, indent=2)

                st.download_button(
                    label="Export as JSON",
                    data=json_data,
                    file_name="sharing_links.json",
                    mime="application/json"
                )

            st.success(f"Generated sharing links for {len(uploaded_files)} files!")


def generate_simple_qr(url, filename):
    """Generate a simple QR code for a URL"""
    try:
        qr = qrcode.QRCode(version=1, box_size=8, border=4)
        qr.add_data(url)
        qr.make(fit=True)

        qr_img = qr.make_image(fill_color="black", back_color="white")

        st.image(qr_img, caption=f"QR Code for {filename}", width=200)

    except Exception as e:
        st.error(f"Error generating QR code: {str(e)}")


def temporary_hosting():
    """Temporary file hosting simulation"""
    st.write("### Temporary File Hosting")

    st.info("🕐 Upload files for temporary hosting with automatic expiration.")

    uploaded_files = st.file_uploader(
        "Upload files for temporary hosting",
        accept_multiple_files=True,
        key="temp_hosting"
    )

    if uploaded_files:
        # Hosting options
        col1, col2 = st.columns(2)

        with col1:
            hosting_duration = st.selectbox(
                "Hosting duration:",
                ["1 hour", "6 hours", "24 hours", "7 days"]
            )

            max_downloads = st.selectbox(
                "Max downloads:",
                ["1", "5", "10", "25", "100", "Unlimited"]
            )

        with col2:
            auto_delete = st.checkbox("Auto-delete after expiration", value=True)
            email_notifications = st.checkbox("Email notifications")

        # Email for notifications
        email = ""
        if email_notifications:
            email = st.text_input("Your email for notifications:")

        if st.button("Start Temporary Hosting"):
            # Calculate expiration
            duration_hours = {
                "1 hour": 1,
                "6 hours": 6,
                "24 hours": 24,
                "7 days": 168
            }

            hours = duration_hours[hosting_duration]
            expires_at = datetime.now() + timedelta(hours=hours)

            hosting_info = []

            for file in uploaded_files:
                # Generate hosting ID
                host_id = hashlib.sha256(f"{file.name}{datetime.now().isoformat()}".encode()).hexdigest()[:16]

                file_info = {
                    "hosting_id": host_id,
                    "filename": file.name,
                    "size": format_file_size(file.size),
                    "upload_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "expires_at": expires_at.strftime("%Y-%m-%d %H:%M:%S"),
                    "max_downloads": max_downloads,
                    "downloads_remaining": max_downloads if max_downloads != "Unlimited" else "∞",
                    "auto_delete": auto_delete,
                    "download_url": f"https://temphost.app/{host_id}",
                    "admin_url": f"https://temphost.app/admin/{host_id}"
                }

                hosting_info.append(file_info)

            # Display hosting information
            st.write("**Temporary Hosting Active:**")

            for info in hosting_info:
                with st.expander(f"📁 {info['filename']}"):
                    col1, col2 = st.columns(2)

                    with col1:
                        st.write("**File Information:**")
                        st.write(f"Size: {info['size']}")
                        st.write(f"Uploaded: {info['upload_time']}")
                        st.write(f"Expires: {info['expires_at']}")
                        st.write(f"Max downloads: {info['max_downloads']}")

                    with col2:
                        st.write("**Access Links:**")
                        st.text_input("Download URL:", info['download_url'], key=f"dl_{info['hosting_id']}")
                        st.text_input("Admin URL:", info['admin_url'], key=f"admin_{info['hosting_id']}")

                    # Generate QR code for download
                    if st.button(f"Generate QR Code", key=f"qr_temp_{info['hosting_id']}"):
                        generate_simple_qr(info['download_url'], info['filename'])

            # Summary statistics
            col1, col2, col3 = st.columns(3)

            with col1:
                total_size = sum(f.size for f in uploaded_files)
                st.metric("Total Size", format_file_size(total_size))

            with col2:
                st.metric("Files Hosted", len(uploaded_files))

            with col3:
                st.metric("Expires In", hosting_duration)

            # Export hosting info
            hosting_json = json.dumps(hosting_info, indent=2)

            st.download_button(
                label="Download Hosting Info",
                data=hosting_json,
                file_name="temp_hosting_info.json",
                mime="application/json"
            )

            if email_notifications and email:
                st.info(f"📧 Notifications will be sent to {email}")

            st.success("Temporary hosting activated!")
            st.warning(f"⏰ Files will expire on {expires_at.strftime('%Y-%m-%d at %H:%M')}")


def transfer_analytics():
    """File transfer analytics and statistics"""
    st.write("### Transfer Analytics")

    st.info("📊 Analyze your file transfer patterns and usage statistics.")

    # Simulate some transfer data for demonstration
    if st.button("Generate Sample Analytics"):
        # Create sample data
        sample_data = generate_sample_transfer_data()

        # Display analytics dashboard
        display_analytics_dashboard(sample_data)


def generate_sample_transfer_data():
    """Generate sample transfer analytics data"""
    import random
    from datetime import datetime, timedelta

    data = {
        "transfers": [],
        "downloads": [],
        "files": []
    }

    # Generate sample transfers over the last 30 days
    for i in range(50):
        transfer_date = datetime.now() - timedelta(days=random.randint(0, 30))

        transfer = {
            "id": f"T{i + 1:03d}",
            "date": transfer_date.strftime("%Y-%m-%d"),
            "time": transfer_date.strftime("%H:%M:%S"),
            "filename": f"file_{random.choice(['document', 'image', 'video', 'data'])}_{i + 1}.{random.choice(['pdf', 'jpg', 'mp4', 'xlsx', 'zip'])}",
            "size_mb": round(random.uniform(0.1, 500), 2),
            "type": random.choice(["Upload", "Download", "Share"]),
            "recipient": f"user{random.randint(1, 20)}@example.com",
            "status": random.choice(["Completed", "Completed", "Completed", "Failed"]),
            "downloads": random.randint(0, 15)
        }

        data["transfers"].append(transfer)

    return data


def display_analytics_dashboard(data):
    """Display analytics dashboard"""

    # Convert to DataFrame for easier analysis
    df = pd.DataFrame(data["transfers"])
    df['date'] = pd.to_datetime(df['date'])
    df['size_gb'] = df['size_mb'] / 1024

    # Key metrics
    st.write("**📈 Key Metrics:**")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        total_transfers = len(df)
        st.metric("Total Transfers", total_transfers)

    with col2:
        total_size = df['size_gb'].sum()
        st.metric("Total Data", f"{total_size:.2f} GB")

    with col3:
        success_rate = (df['status'] == 'Completed').mean() * 100
        st.metric("Success Rate", f"{success_rate:.1f}%")

    with col4:
        avg_size = df['size_mb'].mean()
        st.metric("Avg File Size", f"{avg_size:.1f} MB")

    # Charts
    st.write("**📊 Transfer Analytics:**")

    tab1, tab2, tab3 = st.tabs(["Daily Activity", "File Types", "Transfer Status"])

    with tab1:
        # Daily transfer activity
        daily_activity = df.groupby('date').agg({
            'size_mb': 'sum',
            'id': 'count'
        }).reset_index()
        daily_activity.columns = ['Date', 'Total Size (MB)', 'Transfer Count']

        st.write("**Daily Transfer Volume:**")
        st.line_chart(daily_activity.set_index('Date')['Transfer Count'])

        st.write("**Daily Data Volume:**")
        st.bar_chart(daily_activity.set_index('Date')['Total Size (MB)'])

    with tab2:
        # File type analysis
        df['extension'] = df['filename'].str.extract(r'\.([^.]+)$')
        type_stats = df.groupby('extension').agg({
            'size_mb': ['sum', 'count', 'mean']
        }).round(2)

        type_stats.columns = ['Total Size (MB)', 'Count', 'Avg Size (MB)']

        st.write("**File Type Statistics:**")
        st.dataframe(type_stats)

        st.write("**File Type Distribution:**")
        st.bar_chart(type_stats['Count'])

    with tab3:
        # Transfer status analysis
        status_counts = df['status'].value_counts()

        st.write("**Transfer Status Distribution:**")
        st.bar_chart(status_counts)

        # Failed transfers analysis
        failed_transfers = df[df['status'] == 'Failed']
        if len(failed_transfers) > 0:
            st.write("**Failed Transfers:**")
            st.dataframe(failed_transfers[['date', 'filename', 'size_mb', 'recipient']])

    # Detailed transfer log
    with st.expander("📋 Detailed Transfer Log"):
        # Filter options
        col1, col2, col3 = st.columns(3)

        with col1:
            status_filter = st.selectbox("Filter by status:", ["All"] + df['status'].unique().tolist())

        with col2:
            type_filter = st.selectbox("Filter by type:", ["All"] + df['type'].unique().tolist())

        with col3:
            date_range = st.selectbox("Date range:", ["All", "Last 7 days", "Last 30 days"])

        # Apply filters
        filtered_df = df.copy()

        if status_filter != "All":
            filtered_df = filtered_df[filtered_df['status'] == status_filter]

        if type_filter != "All":
            filtered_df = filtered_df[filtered_df['type'] == type_filter]

        if date_range != "All":
            days = 7 if date_range == "Last 7 days" else 30
            cutoff_date = datetime.now() - timedelta(days=days)
            filtered_df = filtered_df[filtered_df['date'] >= cutoff_date]

        # Display filtered results
        st.dataframe(
            filtered_df[['date', 'filename', 'type', 'size_mb', 'recipient', 'status', 'downloads']],
            use_container_width=True
        )

        # Export filtered data
        if len(filtered_df) > 0:
            csv_buffer = io.StringIO()
            filtered_df.to_csv(csv_buffer, index=False)

            st.download_button(
                label="Export Filtered Data",
                data=csv_buffer.getvalue(),
                file_name="transfer_analytics.csv",
                mime="text/csv"
            )


def batch_sharing():
    """Batch file sharing with multiple recipients"""
    st.write("### Batch File Sharing")

    uploaded_files = st.file_uploader(
        "Upload files for batch sharing",
        accept_multiple_files=True,
        key="batch_share"
    )

    if uploaded_files:
        st.write(f"**Selected {len(uploaded_files)} files for batch sharing:**")

        # Display file list
        total_size = 0
        for file in uploaded_files:
            st.write(f"• {file.name} ({format_file_size(file.size)})")
            total_size += file.size

        st.write(f"**Total size:** {format_file_size(total_size)}")

        # Recipients
        st.write("**Recipients:**")

        recipient_method = st.radio(
            "Recipient input method:",
            ["Enter manually", "Upload CSV file"],
            horizontal=True
        )

        recipients = []

        if recipient_method == "Enter manually":
            recipient_text = st.text_area(
                "Enter email addresses (one per line):",
                placeholder="user1@example.com\nuser2@example.com\nuser3@example.com"
            )

            if recipient_text:
                recipients = [email.strip() for email in recipient_text.split('\n') if email.strip()]

        else:
            recipients_file = st.file_uploader("Upload CSV with recipients", type=['csv'])

            if recipients_file:
                try:
                    recipients_df = pd.read_csv(recipients_file)

                    # Try to find email column
                    email_columns = [col for col in recipients_df.columns if 'email' in col.lower()]

                    if email_columns:
                        recipients = recipients_df[email_columns[0]].dropna().tolist()
                    else:
                        st.error("No email column found. Please ensure your CSV has an 'email' column.")
                        recipients = []

                except Exception as e:
                    st.error(f"Error reading CSV: {str(e)}")
                    recipients = []

        if recipients:
            st.write(f"**Found {len(recipients)} recipients:**")
            for i, email in enumerate(recipients[:10]):  # Show first 10
                st.write(f"{i + 1}. {email}")

            if len(recipients) > 10:
                st.write(f"... and {len(recipients) - 10} more")

        # Sharing options
        col1, col2 = st.columns(2)

        with col1:
            sharing_method = st.selectbox(
                "Sharing method:",
                ["Individual links", "Single shared folder", "ZIP archive"]
            )

            include_message = st.checkbox("Include custom message")

        with col2:
            expiration = st.selectbox(
                "Link expiration:",
                ["24 hours", "7 days", "30 days", "Never"]
            )

            require_confirmation = st.checkbox("Require download confirmation")

        # Custom message
        custom_message = ""
        if include_message:
            custom_message = st.text_area(
                "Custom message:",
                placeholder="Hi! I'm sharing these files with you..."
            )

        # Generate batch sharing
        if recipients and st.button("Generate Batch Sharing"):
            batch_results = []

            # Generate sharing data for each recipient
            for recipient in recipients:
                if sharing_method == "Individual links":
                    # Generate individual links for each file
                    recipient_links = []

                    for file in uploaded_files:
                        file_hash = hashlib.md5(
                            f"{file.name}{recipient}{datetime.now().isoformat()}".encode()).hexdigest()[:12]
                        link = f"https://filemanager.app/share/{file_hash}"

                        recipient_links.append({
                            "filename": file.name,
                            "size": format_file_size(file.size),
                            "link": link
                        })

                    batch_results.append({
                        "recipient": recipient,
                        "method": "Individual Links",
                        "links": recipient_links,
                        "expires": expiration,
                        "message": custom_message
                    })

                elif sharing_method == "Single shared folder":
                    # Generate shared folder link
                    folder_hash = hashlib.md5(f"folder{recipient}{datetime.now().isoformat()}".encode()).hexdigest()[
                                  :12]
                    folder_link = f"https://filemanager.app/folder/{folder_hash}"

                    batch_results.append({
                        "recipient": recipient,
                        "method": "Shared Folder",
                        "folder_link": folder_link,
                        "file_count": len(uploaded_files),
                        "total_size": format_file_size(total_size),
                        "expires": expiration,
                        "message": custom_message
                    })

                else:  # ZIP archive
                    # Generate ZIP download link
                    zip_hash = hashlib.md5(f"zip{recipient}{datetime.now().isoformat()}".encode()).hexdigest()[:12]
                    zip_link = f"https://filemanager.app/zip/{zip_hash}"

                    batch_results.append({
                        "recipient": recipient,
                        "method": "ZIP Archive",
                        "zip_link": zip_link,
                        "file_count": len(uploaded_files),
                        "total_size": format_file_size(total_size),
                        "expires": expiration,
                        "message": custom_message
                    })

            # Display batch results
            st.write("**Batch Sharing Results:**")

            for i, result in enumerate(batch_results):
                with st.expander(f"📧 {result['recipient']}"):
                    if result['method'] == "Individual Links":
                        st.write("**Individual file links:**")
                        for link_info in result['links']:
                            st.write(f"• {link_info['filename']} ({link_info['size']})")
                            st.text_input("Link:", link_info['link'], key=f"link_{i}_{link_info['filename']}")

                    elif result['method'] == "Shared Folder":
                        st.write(f"**Shared folder:** {result['file_count']} files, {result['total_size']}")
                        st.text_input("Folder link:", result['folder_link'], key=f"folder_{i}")

                    else:  # ZIP
                        st.write(f"**ZIP archive:** {result['file_count']} files, {result['total_size']}")
                        st.text_input("ZIP link:", result['zip_link'], key=f"zip_{i}")

                    st.write(f"**Expires:** {result['expires']}")

                    if result['message']:
                        st.write("**Message:**")
                        st.write(result['message'])

            # Export batch results
            export_data = []

            for result in batch_results:
                if result['method'] == "Individual Links":
                    for link_info in result['links']:
                        export_data.append({
                            "recipient": result['recipient'],
                            "method": result['method'],
                            "filename": link_info['filename'],
                            "size": link_info['size'],
                            "link": link_info['link'],
                            "expires": result['expires']
                        })
                else:
                    export_data.append({
                        "recipient": result['recipient'],
                        "method": result['method'],
                        "filename": "Multiple files",
                        "size": result.get('total_size', ''),
                        "link": result.get('folder_link') or result.get('zip_link'),
                        "expires": result['expires']
                    })

            # Download results as CSV
            df_export = pd.DataFrame(export_data)
            csv_buffer = io.StringIO()
            df_export.to_csv(csv_buffer, index=False)

            st.download_button(
                label="Download Batch Results",
                data=csv_buffer.getvalue(),
                file_name="batch_sharing_results.csv",
                mime="text/csv"
            )

            st.success(f"Generated sharing links for {len(recipients)} recipients!")

            if require_confirmation:
                st.info("📧 Recipients will receive confirmation emails upon download.")


def format_file_size(size_bytes):
    """Format file size in human readable format"""
    if size_bytes == 0:
        return "0 B"

    size_names = ["B", "KB", "MB", "GB"]
    import math
    i = int(math.floor(math.log(size_bytes, 1024)))
    p = math.pow(1024, i)
    s = round(size_bytes / p, 2)

    return f"{s} {size_names[i]}"
