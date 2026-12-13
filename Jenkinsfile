pipeline {

    agent any

    options {
        timestamps()
    }

    stages {

        stage('Git Checkout') {
            steps {
                echo 'Downloading Movie Booking Project'

               checkout scmGit(branches: [[name: '*/main']], extensions: [], userRemoteConfigs: [[credentialsId: 'booking', url: 'https://github.com/kishorechikkala-2884/python-project.git']])
            }
        }

        stage('Python Version Check') {
            steps {
                sh '''
                    python3 --version
                    python3 -m pip --version
                '''
            }
        }

        stage('Create Virtual Environment') {
            steps {
                sh '''
                    python3 -m venv .venv
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    .venv/bin/python -m pip install --upgrade pip

                    .venv/bin/python -m pip install -r requirements.txt
                '''
            }
        }

        stage('Python Code Compilation') {
            steps {
                sh '''
                    .venv/bin/python -m compileall -q app.py src config tests
                '''
            }
        }

        stage('Run Python Tests') {
            steps {
                sh '''
                    .venv/bin/python -m pytest -v \
                    --junitxml=test-results.xml
                '''
            }
        }

        stage('Application Verification') {
            steps {
                sh '''
                    .venv/bin/python -c "
                    from app import create_app
                    app = create_app({'TESTING': True})
                    response = app.test_client().get('/')
                    assert response.status_code == 200
                    print('Movie Booking Application is working')
                    "
                '''
            }
        }
    }

    post {

        always {
            junit allowEmptyResults: true,
                  testResults: 'test-results.xml'
        }

        success {
            echo 'Movie Ticket Booking Pipeline SUCCESS'
        }

        failure {
            echo 'Movie Ticket Booking Pipeline FAILED'
        }
    }
}
