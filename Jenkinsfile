pipeline {
    // Run every stage on the Jenkins Agent, never on the Controller
    agent { label 'sp23-bcs-014-linux' }

    options {
        skipDefaultCheckout()
    }

    // Check GitHub every minute and build automatically when a new commit is pushed
    triggers {
        pollSCM('* * * * *')
    }

    environment {
        REPORT_URL = 'http://host.docker.internal:5001/report'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                sh 'git log -1 --pretty=format:"Building commit %h by %an: %s%n"'
            }
        }

        stage('Environment Check') {
            steps {
                echo "Job name     : ${env.JOB_NAME}"
                echo "Build number : ${env.BUILD_NUMBER}"
                echo "Agent name   : ${env.NODE_NAME}"
                sh 'echo "Container    : $(hostname)"; echo "Workspace    : $(pwd)"; python3 --version'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --quiet --upgrade pip
                    pip install --quiet -r requirements.txt
                    pip list | grep -i -E "flask|pytest"
                '''
            }
        }

        stage('Test') {
            steps {
                sh 'mkdir -p reports'
                // A failing test marks the build FAILED, but the next stages still run
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '. .venv/bin/activate && pytest -v --junitxml=reports/junit.xml'
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh 'python3 generate_report.py reports/junit.xml reports/test-report.json'
                sh 'cat reports/test-report.json'
            }
        }

        stage('Archive Artifacts') {
            steps {
                junit allowEmptyResults: true, testResults: 'reports/junit.xml'
                archiveArtifacts artifacts: 'reports/*', fingerprint: true
            }
        }

        stage('Send Report') {
            steps {
                sh 'curl -sS --fail -X POST -H "Content-Type: application/json" --data @reports/test-report.json "$REPORT_URL"'
            }
        }
    }

    post {
        always {
            echo "Pipeline finished with result: ${currentBuild.currentResult}"
        }
    }
}
