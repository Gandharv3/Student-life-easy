

      - name: Set up JDK
        uses: actions/setup-java@v4
        with:
          java-version: '17'
          distribution: 'temurin'

      - name: Grant execute permission for gradlew
        run: chmod +x 


      - name: Build with Gradle
        run: ./

      - name: Upload APK
        uses: actions/u
