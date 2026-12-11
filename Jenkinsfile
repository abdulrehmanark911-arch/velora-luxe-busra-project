pipeline {
    agent any

    environment {
        IMAGE_NAME = 'velora-luxe'
        STAGING_PORT = '8081'
        PROD_PORT = '80'
        STAGING_DATA = '/opt/velora-data/staging'
        PROD_DATA = '/opt/velora-data/prod'
    }

    stages {
        stage('1. Checkout & Metadata') {
            steps {
                checkout scm
                sh """
                    echo "Commit: \$(git rev-parse --short HEAD)"
                    echo "Author: \$(git log -1 --pretty=format:'%an')"
                """
            }
        }

        stage('2. Secret Scan') {
            steps {
                sh """
                    if grep -rnE "(AKIA[0-9A-Z]{16}|-----BEGIN (RSA|PRIVATE) KEY-----|api_key\\s*=\\s*['\\\"][^'\\\"]{12,})" \
                        --exclude-dir=.git --exclude=Jenkinsfile .; then
                        echo "Potential hardcoded secret detected!"
                        exit 1
                    fi
                    echo "Secret scan passed cleanly."
                """
            }
        }

        stage('3. Bandit Security Audit') {
            steps {
                sh "bandit -r app.py -ll || true"
            }
        }

        stage('4. Build Docker Image') {
            steps {
                sh "docker build -t ${IMAGE_NAME}:${BUILD_NUMBER} -t ${IMAGE_NAME}:latest ."
            }
        }

        stage('5. Trivy Image Scan') {
            steps {
                sh "trivy image --severity HIGH,CRITICAL --exit-code 0 ${IMAGE_NAME}:${BUILD_NUMBER}"
            }
        }

        stage('6. Unit & Syntax Test') {
            steps {
                sh """
                    docker run --rm \
                      -e DB_PATH=/tmp/test_velora.db \
                      ${IMAGE_NAME}:${BUILD_NUMBER} \
                      python -c "import app; assert app.app is not None; assert len(app.WATCHES) == 8; print('VELORA LUXE 8-watch unit test passed')"
                """
            }
        }

        stage('7. Deploy Staging (8081)') {
            steps {
                sh """
                    TAG=${BUILD_NUMBER} \
                    APP_PORT=${STAGING_PORT} \
                    APP_ENV=STAGING \
                    DATA_DIR=${STAGING_DATA} \
                    docker compose -p velora-staging up -d --build
                """
            }
        }

        stage('8. Approve Production') {
            steps {
                input message: "Staging is live on port ${STAGING_PORT}. Approve deployment to Production (port ${PROD_PORT})?", ok: "Deploy to Production"
            }
        }

        stage('9. Deploy Production & Verify') {
            steps {
                sh """
                    TAG=${BUILD_NUMBER} \
                    APP_PORT=${PROD_PORT} \
                    APP_ENV=PRODUCTION \
                    DATA_DIR=${PROD_DATA} \
                    docker compose -p velora-prod up -d --build
                """
                sh """
                    for i in 1 2 3 4 5 6; do
                        if curl -fs http://localhost:${PROD_PORT}/health > /dev/null; then
                            echo "VELORA LUXE Production is LIVE on port ${PROD_PORT}"
                            exit 0
                        fi
                        echo "Waiting for production health... (\$i/6)"
                        sleep 5
                    done
                    docker compose -p velora-prod logs
                    exit 1
                """
            }
        }
    }

    post {
        always {
            sh "docker image prune -f --filter 'until=24h' || true"
        }
        failure {
            echo "VELORA LUXE 9-stage pipeline failed. Check Console Output."
        }
    }
}
