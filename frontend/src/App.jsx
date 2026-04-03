import { useState, useEffect } from 'react'
import axios from 'axios'
import './App.css'

function App() {
  const [activeTab, setActiveTab] = useState('chat')
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [file, setFile] = useState(null)
  const [fileText, setFileText] = useState('')
  const [uploadStatus, setUploadStatus] = useState('idle')
  const [course, setCourse] = useState('')
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')
  const [learningPlan, setLearningPlan] = useState('')
  const [knowledgeContent, setKnowledgeContent] = useState('')
  const [knowledgeResults, setKnowledgeResults] = useState([])
  const [searchQuery, setSearchQuery] = useState('')
  const [knowledgeFile, setKnowledgeFile] = useState(null)
  
  const [userProfile, setUserProfile] = useState(null)
  const [showProfileModal, setShowProfileModal] = useState(false)
  const [profileForm, setProfileForm] = useState({
    current_level: '初学者',
    daily_study_time: 60,
    study_goal: '技能掌握',
    available_days: ['周一', '周二', '周三', '周四', '周五'],
    learning_style: '混合',
    background_knowledge: '',
    weak_areas: [],
    strong_areas: []
  })
  
  const [currentPlan, setCurrentPlan] = useState(null)
  const [progressStats, setProgressStats] = useState(null)
  const [showProgressView, setShowProgressView] = useState(false)
  const [taskRecommendations, setTaskRecommendations] = useState({})
  const [adjustmentSuggestions, setAdjustmentSuggestions] = useState([])
  const [learningReport, setLearningReport] = useState(null)
  const [showReport, setShowReport] = useState(false)

  useEffect(() => {
    checkUserProfile()
  }, [])

  const checkUserProfile = async () => {
    try {
      const response = await axios.get('/api/user/profile')
      if (response.data.profile) {
        setUserProfile(response.data.profile)
      }
    } catch (error) {
      console.error('检查用户画像失败:', error)
    }
  }

  const handleSaveProfile = async () => {
    setIsLoading(true)
    console.log('正在保存用户画像:', profileForm)
    try {
      const response = await axios.post('/api/user/profile', profileForm)
      console.log('保存响应:', response.data)
      if (response.data && response.data.profile) {
        setUserProfile(response.data.profile)
        setShowProfileModal(false)
        alert('用户画像保存成功！')
      } else {
        alert('保存失败：响应数据异常')
      }
    } catch (error) {
      console.error('保存用户画像失败:', error)
      console.error('错误详情:', error.response?.data || error.message)
      alert('保存失败：' + (error.response?.data?.error || error.message || '请稍后重试'))
    } finally {
      setIsLoading(false)
    }
  }

  const handleAsk = async () => {
    if (!question) return
    setIsLoading(true)
    try {
      const response = await axios.post('/api/chat/ask', { question })
      setAnswer(response.data.answer)
    } catch (error) {
      setAnswer('出错了，请稍后重试')
      console.error(error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleFileUpload = async (e) => {
    const selectedFile = e.target.files[0]
    if (!selectedFile) return
    setFile(selectedFile)
    setUploadStatus('uploading')
    setFileText('')
    try {
      const formData = new FormData()
      formData.append('file', selectedFile)
      const response = await axios.post('/api/documents/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      })
      setUploadStatus('completed')
      setFileText(response.data.text)
    } catch (error) {
      setUploadStatus('error')
      setFileText('文件处理失败，请稍后重试')
      console.error(error)
    }
  }

  const handleGeneratePlan = async () => {
    if (!course || !startDate || !endDate) return
    
    if (!userProfile) {
      alert('请先完善个人信息，以便生成更适合您的学习计划')
      setShowProfileModal(true)
      return
    }
    
    setIsLoading(true)
    try {
      const response = await axios.post('/api/learning-plan/generate', {
        course, 
        start_date: startDate, 
        end_date: endDate,
        user_profile: userProfile
      })
      setLearningPlan(response.data.plan)
      setCurrentPlan(null)
      setProgressStats(null)
    } catch (error) {
      setLearningPlan('生成学习计划失败，请稍后重试')
      console.error(error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleSavePlan = async () => {
    if (!learningPlan) return
    setIsLoading(true)
    try {
      const response = await axios.post('/api/learning-progress/save', {
        plan_text: learningPlan,
        course,
        start_date: startDate,
        end_date: endDate
      })
      setCurrentPlan(response.data.plan)
      alert('学习计划已保存，现在可以跟踪进度了！')
      fetchProgressStats(response.data.plan.plan_id)
      fetchRecommendations(response.data.plan.plan_id)
    } catch (error) {
      alert('保存计划失败，请稍后重试')
      console.error(error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleUpdateProgress = async (taskId, status, actualTime = null) => {
    if (!currentPlan) return
    setIsLoading(true)
    try {
      const response = await axios.post('/api/learning-progress/progress', {
        plan_id: currentPlan.plan_id,
        task_id: taskId,
        status,
        actual_time: actualTime
      })
      setCurrentPlan(response.data.plan)
      fetchProgressStats(currentPlan.plan_id)
      fetchAdjustmentSuggestions(currentPlan.plan_id)
    } catch (error) {
      alert('更新进度失败，请稍后重试')
      console.error(error)
    } finally {
      setIsLoading(false)
    }
  }

  const fetchProgressStats = async (planId) => {
    try {
      const response = await axios.get(`/api/learning-progress/stats/${planId}`)
      setProgressStats(response.data.stats)
    } catch (error) {
      console.error('获取进度统计失败:', error)
    }
  }

  const fetchRecommendations = async (planId) => {
    try {
      const response = await axios.get(`/api/learning-progress/recommendations/${planId}`)
      setTaskRecommendations(response.data.recommendations)
    } catch (error) {
      console.error('获取知识推荐失败:', error)
    }
  }

  const fetchAdjustmentSuggestions = async (planId) => {
    try {
      const response = await axios.get(`/api/learning-progress/suggestions/${planId}`)
      setAdjustmentSuggestions(response.data.suggestions)
    } catch (error) {
      console.error('获取调整建议失败:', error)
    }
  }

  const handleApplyAdjustment = async (suggestion) => {
    if (!currentPlan) return
    setIsLoading(true)
    try {
      if (suggestion.action === 'extend_time' || suggestion.action === 'add_content') {
        const response = await axios.post(`/api/learning-progress/adjust/${currentPlan.plan_id}`, {
          ratio: suggestion.data.ratio
        })
        setCurrentPlan(response.data.plan)
        alert('计划已调整！')
      }
    } catch (error) {
      alert('调整失败，请稍后重试')
      console.error(error)
    } finally {
      setIsLoading(false)
    }
  }

  const fetchLearningReport = async (planId) => {
    try {
      const response = await axios.get(`/api/learning-progress/report/${planId}`)
      setLearningReport(response.data.report)
    } catch (error) {
      console.error('获取学习报告失败:', error)
    }
  }

  const handleShowReport = () => {
    if (currentPlan) {
      fetchLearningReport(currentPlan.plan_id)
      setShowReport(true)
    }
  }

  const handleAddKnowledge = async () => {
    if (!knowledgeContent) return
    setIsLoading(true)
    try {
      await axios.post('/api/knowledge/add', {
        content: knowledgeContent
      })
      alert('知识已成功添加到知识库')
      setKnowledgeContent('')
    } catch (error) {
      alert('添加知识失败，请稍后重试')
      console.error(error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleKnowledgeFileUpload = async (e) => {
    const selectedFile = e.target.files[0]
    if (!selectedFile) return
    setKnowledgeFile(selectedFile)
    setIsLoading(true)
    try {
      const formData = new FormData()
      formData.append('file', selectedFile)
      const response = await axios.post('/api/knowledge/add/file', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      })
      alert(response.data.message || '文件已成功解析并添加到知识库')
      setKnowledgeFile(null)
    } catch (error) {
      alert('文件处理失败，请稍后重试')
      console.error(error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleSearchKnowledge = async () => {
    if (!searchQuery) return
    setIsLoading(true)
    try {
      const response = await axios.post('/api/knowledge/search', {
        query: searchQuery
      })
      setKnowledgeResults(response.data.results)
    } catch (error) {
      setKnowledgeResults([])
      console.error(error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleDayToggle = (day) => {
    const currentDays = profileForm.available_days || []
    const days = [...currentDays]
    const index = days.indexOf(day)
    if (index > -1) {
      days.splice(index, 1)
    } else {
      days.push(day)
    }
    setProfileForm({...profileForm, available_days: days})
  }

  return (
    <div className="app">
      <h1>AI学习助手</h1>
      
      <div className="user-info-bar">
        {userProfile && userProfile.current_level ? (
          <span className="profile-status">
            ✓ 已设置学习偏好 | 水平: {userProfile.current_level || '未设置'} | 每日学习: {userProfile.daily_study_time || 0}分钟
            <button type="button" className="edit-profile-btn" onClick={() => {
              setProfileForm({
                current_level: userProfile.current_level || '初学者',
                daily_study_time: userProfile.daily_study_time || 60,
                study_goal: userProfile.study_goal || '技能掌握',
                available_days: userProfile.available_days || ['周一', '周二', '周三', '周四', '周五'],
                learning_style: userProfile.learning_style || '混合',
                background_knowledge: userProfile.background_knowledge || '',
                weak_areas: userProfile.weak_areas || [],
                strong_areas: userProfile.strong_areas || []
              })
              setShowProfileModal(true)
            }}>
              修改
            </button>
          </span>
        ) : (
          <button type="button" className="setup-profile-btn" onClick={() => {
            setProfileForm({
              current_level: '初学者',
              daily_study_time: 60,
              study_goal: '技能掌握',
              available_days: ['周一', '周二', '周三', '周四', '周五'],
              learning_style: '混合',
              background_knowledge: '',
              weak_areas: [],
              strong_areas: []
            })
            setShowProfileModal(true)
          }}>
            完善学习偏好设置
          </button>
        )}
      </div>

      <div className="tabs">
        <button type="button"
          className={activeTab === 'chat' ? 'active' : ''}
          onClick={() => setActiveTab('chat')}
        >
          智能问答
        </button>
        <button type="button"
          className={activeTab === 'documents' ? 'active' : ''}
          onClick={() => setActiveTab('documents')}
        >
          文档解析
        </button>
        <button type="button"
          className={activeTab === 'learning-plan' ? 'active' : ''}
          onClick={() => setActiveTab('learning-plan')}
        >
          学习计划
        </button>
        <button type="button"
          className={activeTab === 'knowledge' ? 'active' : ''}
          onClick={() => setActiveTab('knowledge')}
        >
          知识库
        </button>
      </div>
      
      <div className="content">
        {activeTab === 'chat' && (
          <div className="chat-section">
            <div className="input-section">
              <input
                type="text"
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                placeholder="请输入您的问题..."
              />
              <button type="button" onClick={handleAsk} disabled={isLoading}>
                {isLoading ? '思考中...' : '提问'}
              </button>
            </div>
            {answer && (
              <div className="answer-section">
                <h3>回答：</h3>
                <p>{answer}</p>
              </div>
            )}
          </div>
        )}

        {activeTab === 'documents' && (
          <div className="document-section">
            <input
                type="file"
                accept=".docx,.doc,.pdf,.pptx"
                onChange={handleFileUpload}
              />
            {file && <p>已选择文件：{file.name}</p>}
            {uploadStatus === 'uploading' && <p className="status-uploading">正在上传和解析文件...</p>}
            {uploadStatus === 'completed' && <p className="status-completed">✓ 解析完成</p>}
            {uploadStatus === 'error' && <p className="status-error">解析失败，请重试</p>}
            {fileText && (
              <div className="text-section">
                <h3>解析结果：</h3>
                <pre>{fileText}</pre>
              </div>
            )}
          </div>
        )}

        {activeTab === 'learning-plan' && (
          <div className="learning-plan-section">
            <div className="form-section">
              <input
                type="text"
                value={course}
                onChange={(e) => setCourse(e.target.value)}
                placeholder="课程名称"
              />
              <input
                type="date"
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
              />
              <input
                type="date"
                value={endDate}
                onChange={(e) => setEndDate(e.target.value)}
              />
              <button type="button" onClick={handleGeneratePlan} disabled={isLoading}>
                {isLoading ? '生成中...' : '生成学习计划'}
              </button>
            </div>

            {learningPlan && (
              <div className="plan-section">
                <h3>学习计划：</h3>
                <pre>{learningPlan}</pre>
                {!currentPlan && (
                  <button type="button" className="save-plan-btn" onClick={handleSavePlan} disabled={isLoading}>
                    保存计划并开始跟踪进度
                  </button>
                )}
              </div>
            )}

            {currentPlan && progressStats && (
              <div className="progress-section">
                <div className="progress-header">
                  <h3>学习进度跟踪</h3>
                  <button type="button" className="report-btn" onClick={handleShowReport}>
                    📊 查看学习报告
                  </button>
                </div>
                
                {adjustmentSuggestions.length > 0 && (
                  <div className="adjustment-suggestions">
                    <h4>💡 智能调整建议</h4>
                    {adjustmentSuggestions.map((suggestion, index) => (
                      <div key={index} className={`suggestion-item priority-${suggestion.priority}`}>
                        <div className="suggestion-content">
                          <span className="suggestion-icon">
                            {suggestion.priority === 'high' ? '⚠️' : '📋'}
                          </span>
                          <span className="suggestion-message">{suggestion.message}</span>
                        </div>
                        {(suggestion.action === 'extend_time' || suggestion.action === 'add_content') && (
                          <button type="button"
                            className="apply-suggestion-btn"
                            onClick={() => handleApplyAdjustment(suggestion)}
                            disabled={isLoading}
                          >
                            应用调整
                          </button>
                        )}
                      </div>
                    ))}
                  </div>
                )}
                
                <div className="progress-stats">
                  <div className="stat-item">
                    <span className="stat-label">完成率：</span>
                    <div className="progress-bar">
                      <div className="progress-fill" style={{width: `${progressStats.completion_rate}%`}}></div>
                    </div>
                    <span className="stat-value">{progressStats.completion_rate}%</span>
                  </div>
                  <div className="stat-item">
                    <span className="stat-label">总任务：</span>
                    <span className="stat-value">{progressStats.total_tasks}</span>
                  </div>
                  <div className="stat-item">
                    <span className="stat-label">已完成：</span>
                    <span className="stat-value completed">{progressStats.completed_tasks}</span>
                  </div>
                  <div className="stat-item">
                    <span className="stat-label">已跳过：</span>
                    <span className="stat-value skipped">{progressStats.skipped_tasks}</span>
                  </div>
                  <div className="stat-item">
                    <span className="stat-label">待完成：</span>
                    <span className="stat-value pending">{progressStats.pending_tasks}</span>
                  </div>
                </div>
                
                <div className="tasks-list">
                  <h4>任务列表</h4>
                  {currentPlan.tasks.map((task, index) => (
                    <div key={task.task_id} className={`task-item ${task.status}`}>
                      <div className="task-header">
                        <span className="task-number">任务 {index + 1}</span>
                        <span className="task-title">{task.title}</span>
                        <span className={`task-status ${task.status}`}>
                          {task.status === 'completed' ? '✓ 已完成' : 
                           task.status === 'skipped' ? '⊘ 已跳过' : '○ 待完成'}
                        </span>
                      </div>
                      <div className="task-details">
                        <p>{task.description}</p>
                        <p className="task-meta">
                          预计时间：{task.estimated_time}分钟
                          {task.actual_time && ` | 实际时间：${task.actual_time}分钟`}
                        </p>
                      </div>
                      {taskRecommendations[task.task_id] && taskRecommendations[task.task_id].length > 0 && (
                        <div className="task-recommendations">
                          <h5>📚 相关知识推荐</h5>
                          {taskRecommendations[task.task_id].map((rec, recIndex) => (
                            <div key={recIndex} className="recommendation-item">
                              <div className="rec-header">
                                <span className="rec-keyword">关键词：{rec.keyword}</span>
                                <span className="rec-score">相关度：{(rec.score * 100).toFixed(0)}%</span>
                              </div>
                              <p className="rec-content">{rec.content.substring(0, 200)}{rec.content.length > 200 ? '...' : ''}</p>
                            </div>
                          ))}
                        </div>
                      )}
                      {task.status === 'pending' && (
                        <div className="task-actions">
                          <button type="button"
                            className="complete-btn"
                            onClick={() => {
                              const time = prompt('请输入实际学习时间（分钟）：', task.estimated_time)
                              if (time) handleUpdateProgress(task.task_id, 'completed', parseInt(time))
                            }}
                            disabled={isLoading}
                          >
                            标记完成
                          </button>
                          <button type="button"
                            className="skip-btn"
                            onClick={() => handleUpdateProgress(task.task_id, 'skipped')}
                            disabled={isLoading}
                          >
                            跳过
                          </button>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === 'knowledge' && (
          <div className="knowledge-section">
            <div className="add-knowledge">
              <h3>添加知识</h3>
              <textarea
                value={knowledgeContent}
                onChange={(e) => setKnowledgeContent(e.target.value)}
                placeholder="输入要添加的知识内容..."
                rows={4}
              ></textarea>
              <button type="button" onClick={handleAddKnowledge} disabled={isLoading}>
                {isLoading ? '添加中...' : '添加知识'}
              </button>
            </div>
            <div className="file-upload-section">
              <h3>从文件添加知识</h3>
              <p className="file-hint">支持 Word(.docx, .doc)、PDF(.pdf)、PPT(.pptx) 文档</p>
              <input
                type="file"
                accept=".docx,.doc,.pdf,.pptx"
                onChange={handleKnowledgeFileUpload}
              />
              {knowledgeFile && <p>已选择文件：{knowledgeFile.name}</p>}
              {isLoading && <p className="status-uploading">正在解析文件...</p>}
            </div>
            <div className="search-knowledge">
              <h3>搜索知识</h3>
              <div className="search-input">
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="输入搜索关键词..."
                />
                <button type="button" onClick={handleSearchKnowledge} disabled={isLoading}>
                  {isLoading ? '搜索中...' : '搜索'}
                </button>
              </div>
              {knowledgeResults.length > 0 && (
                <div className="search-results">
                  {knowledgeResults.map((result, index) => (
                    <div key={index} className="result-item">
                      <p>{result.content}</p>
                      <p className="score">相似度：{result.score.toFixed(4)}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}
      </div>

      {showProfileModal && (
        <div className="modal-overlay" onClick={(e) => {
          if (e.target === e.currentTarget) setShowProfileModal(false)
        }}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>学习偏好设置</h2>
              <button 
                type="button"
                className="modal-close-btn" 
                onClick={() => setShowProfileModal(false)}
                aria-label="关闭"
              >
                ×
              </button>
            </div>
            <p className="modal-hint">完善您的学习偏好，我们将为您生成更合适的学习计划</p>
            
            <div className="form-group">
              <label>当前水平：</label>
              <select 
                value={profileForm.current_level}
                onChange={(e) => setProfileForm({...profileForm, current_level: e.target.value})}
              >
                <option value="初学者">初学者 - 刚接触该领域</option>
                <option value="中级">中级 - 有一定基础</option>
                <option value="高级">高级 - 熟练掌握</option>
              </select>
            </div>

            <div className="form-group">
              <label>每日学习时间（分钟）：</label>
              <input
                type="number"
                value={profileForm.daily_study_time}
                onChange={(e) => setProfileForm({...profileForm, daily_study_time: parseInt(e.target.value)})}
                min="15"
                max="480"
              />
            </div>

            <div className="form-group">
              <label>学习目标：</label>
              <select 
                value={profileForm.study_goal}
                onChange={(e) => setProfileForm({...profileForm, study_goal: e.target.value})}
              >
                <option value="考试">考试 - 通过考试或认证</option>
                <option value="技能掌握">技能掌握 - 掌握实际技能</option>
                <option value="兴趣了解">兴趣了解 - 了解基本概念</option>
              </select>
            </div>

            <div className="form-group">
              <label>可用学习天数：</label>
              <div className="day-selector">
                {['周一', '周二', '周三', '周四', '周五', '周六', '周日'].map(day => (
                  <button
                    key={day}
                    type="button"
                    className={profileForm.available_days && profileForm.available_days.includes(day) ? 'day-btn active' : 'day-btn'}
                    onClick={() => handleDayToggle(day)}
                  >
                    {day}
                  </button>
                ))}
              </div>
            </div>

            <div className="form-group">
              <label>偏好学习方式：</label>
              <select 
                value={profileForm.learning_style}
                onChange={(e) => setProfileForm({...profileForm, learning_style: e.target.value})}
              >
                <option value="视频">视频学习</option>
                <option value="阅读">阅读文档</option>
                <option value="实践">动手实践</option>
                <option value="混合">混合方式</option>
              </select>
            </div>

            <div className="form-group">
              <label>相关背景知识（可选）：</label>
              <textarea
                value={profileForm.background_knowledge}
                onChange={(e) => setProfileForm({...profileForm, background_knowledge: e.target.value})}
                placeholder="描述您已掌握的相关知识..."
                rows={3}
              ></textarea>
            </div>

            <div className="modal-buttons">
              <button type="button" className="cancel-btn" onClick={() => setShowProfileModal(false)}>
                取消
              </button>
              <button type="button" className="save-btn" onClick={handleSaveProfile} disabled={isLoading}>
                {isLoading ? '保存中...' : '保存'}
              </button>
            </div>
          </div>
        </div>
      )}

      {showReport && learningReport && (
        <div className="modal-overlay" onClick={(e) => {
          if (e.target === e.currentTarget) setShowReport(false)
        }}>
          <div className="modal-content report-modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>📊 学习效果报告</h2>
              <button 
                type="button"
                className="modal-close-btn" 
                onClick={() => setShowReport(false)}
                aria-label="关闭"
              >
                ×
              </button>
            </div>
            <p className="report-course">课程：{learningReport.course}</p>
            
            <div className="report-score-section">
              <div className={`score-circle level-${learningReport.level}`}>
                <span className="score-value">{learningReport.effectiveness.effectiveness_score}</span>
                <span className="score-label">综合评分</span>
              </div>
              <div className="level-badge">
                <span className={`level-text ${learningReport.level}`}>{learningReport.level}</span>
                <p className="level-advice">{learningReport.advice}</p>
              </div>
            </div>

            <div className="report-metrics">
              <div className="metric-item">
                <span className="metric-label">完成率</span>
                <span className="metric-value">{learningReport.effectiveness.completion_rate}%</span>
              </div>
              <div className="metric-item">
                <span className="metric-label">时间效率</span>
                <span className="metric-value">{learningReport.effectiveness.time_efficiency}%</span>
              </div>
              <div className="metric-item">
                <span className="metric-label">学习连贯性</span>
                <span className="metric-value">{learningReport.effectiveness.consistency_score}%</span>
              </div>
              <div className="metric-item">
                <span className="metric-label">跳过率</span>
                <span className="metric-value">{learningReport.effectiveness.skip_rate}%</span>
              </div>
            </div>

            {learningReport.strengths.length > 0 && (
              <div className="report-section strengths">
                <h4>💪 优势</h4>
                <ul>
                  {learningReport.strengths.map((strength, index) => (
                    <li key={index}>{strength}</li>
                  ))}
                </ul>
              </div>
            )}

            {learningReport.improvements.length > 0 && (
              <div className="report-section improvements">
                <h4>📈 待改进</h4>
                <ul>
                  {learningReport.improvements.map((improvement, index) => (
                    <li key={index}>{improvement}</li>
                  ))}
                </ul>
              </div>
            )}

            <div className="report-section recommendations">
              <h4>💡 建议</h4>
              {learningReport.recommendations.map((rec, index) => (
                <div key={index} className={`recommendation-card priority-${rec.priority}`}>
                  <span className="rec-title">{rec.title}</span>
                  <p className="rec-desc">{rec.description}</p>
                </div>
              ))}
            </div>

            <div className="modal-buttons">
              <button type="button" className="save-btn" onClick={() => setShowReport(false)}>
                关闭
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default App
